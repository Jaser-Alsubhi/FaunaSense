from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from PIL import Image, ImageDraw

from torchvision import models

from project.src.services.inference import CLASS_NAMES, DEVICE, IMAGE_TRANSFORM, MODEL_PATH

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BANK_PATH = PROJECT_ROOT / "artifacts_visual_anomaly_bank.json"
OVERLAY_DIR = PROJECT_ROOT / "data" / "anomaly_overlays"
OVERLAY_DIR.mkdir(parents=True, exist_ok=True)

EPS = 1e-8

FINE_GRID_SIZE = 12
COARSE_GRID_SIZE = 8

GLOBAL_PROJ_DIM = 256
FINE_PATCH_PROJ_DIM = 128
COARSE_PATCH_PROJ_DIM = 128

GLOBAL_PROJ_SEED = 2026
FINE_PATCH_PROJ_SEED = 2027
COARSE_PATCH_PROJ_SEED = 2028

GLOBAL_K = 5
FINE_PATCH_K = 5
COARSE_PATCH_K = 5

_BACKBONE = None
_BANK = None
_GLOBAL_PROJECTION = None
_FINE_PATCH_PROJECTION = None
_COARSE_PATCH_PROJECTION = None


def l2_normalise(x: np.ndarray) -> np.ndarray:
    norm = np.linalg.norm(x, axis=-1, keepdims=True)
    return x / np.clip(norm, EPS, None)


def make_projection(in_dim: int, out_dim: int, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    matrix = rng.normal(0.0, 1.0 / np.sqrt(out_dim), size=(in_dim, out_dim))
    return matrix.astype(np.float32)


def get_global_projection(in_dim: int) -> np.ndarray:
    global _GLOBAL_PROJECTION
    if _GLOBAL_PROJECTION is None:
        _GLOBAL_PROJECTION = make_projection(in_dim, GLOBAL_PROJ_DIM, GLOBAL_PROJ_SEED)
    return _GLOBAL_PROJECTION


def get_fine_patch_projection(in_dim: int) -> np.ndarray:
    global _FINE_PATCH_PROJECTION
    if _FINE_PATCH_PROJECTION is None:
        _FINE_PATCH_PROJECTION = make_projection(in_dim, FINE_PATCH_PROJ_DIM, FINE_PATCH_PROJ_SEED)
    return _FINE_PATCH_PROJECTION


def get_coarse_patch_projection(in_dim: int) -> np.ndarray:
    global _COARSE_PATCH_PROJECTION
    if _COARSE_PATCH_PROJECTION is None:
        _COARSE_PATCH_PROJECTION = make_projection(in_dim, COARSE_PATCH_PROJ_DIM, COARSE_PATCH_PROJ_SEED)
    return _COARSE_PATCH_PROJECTION


class ResNet50FeatureExtractor(nn.Module):
    """
    Outputs:
    - global pooled feature from layer4
    - fine feature map from layer2
    - coarse feature map from layer3
    """

    def __init__(self) -> None:
        super().__init__()
        model = models.resnet50(weights=None)
        model.fc = nn.Linear(model.fc.in_features, len(CLASS_NAMES))
        model.load_state_dict(torch.load(MODEL_PATH, map_location=DEVICE))
        model.eval()

        self.conv1 = model.conv1
        self.bn1 = model.bn1
        self.relu = model.relu
        self.maxpool = model.maxpool
        self.layer1 = model.layer1
        self.layer2 = model.layer2
        self.layer3 = model.layer3
        self.layer4 = model.layer4
        self.avgpool = model.avgpool

    def forward(self, x: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        x = self.conv1(x)
        x = self.bn1(x)
        x = self.relu(x)
        x = self.maxpool(x)

        x = self.layer1(x)
        layer2 = self.layer2(x)
        layer3 = self.layer3(layer2)
        layer4 = self.layer4(layer3)

        pooled = self.avgpool(layer4).flatten(1)
        return pooled, layer2, layer3


def load_backbone() -> ResNet50FeatureExtractor:
    global _BACKBONE

    if _BACKBONE is None:
        backbone = ResNet50FeatureExtractor().to(DEVICE)
        backbone.eval()
        _BACKBONE = backbone

    return _BACKBONE


def load_bank() -> dict[str, Any]:
    global _BANK

    if _BANK is None:
        if not BANK_PATH.exists():
            raise FileNotFoundError(
                f"Visual anomaly bank not found at {BANK_PATH}. "
                f"Run scripts/build_visual_anomaly_bank.py first."
            )
        _BANK = json.loads(BANK_PATH.read_text())

    return _BANK


def extract_features(image_path: str) -> dict[str, np.ndarray]:
    backbone = load_backbone()

    image = Image.open(image_path).convert("RGB")
    x = IMAGE_TRANSFORM(image).unsqueeze(0).to(DEVICE)

    with torch.no_grad():
        global_raw, layer2_map, layer3_map = backbone(x)

        fine_map = F.adaptive_avg_pool2d(layer2_map, (FINE_GRID_SIZE, FINE_GRID_SIZE))
        coarse_map = F.adaptive_avg_pool2d(layer3_map, (COARSE_GRID_SIZE, COARSE_GRID_SIZE))

        fine_map = fine_map[0].permute(1, 2, 0).contiguous().cpu().numpy()
        coarse_map = coarse_map[0].permute(1, 2, 0).contiguous().cpu().numpy()
        global_raw = global_raw[0].cpu().numpy()

    global_proj = get_global_projection(global_raw.shape[0])
    fine_proj = get_fine_patch_projection(fine_map.shape[-1])
    coarse_proj = get_coarse_patch_projection(coarse_map.shape[-1])

    global_feat = global_raw @ global_proj
    global_feat = l2_normalise(global_feat.astype(np.float32))

    fine_patches = fine_map.reshape(-1, fine_map.shape[-1]) @ fine_proj
    fine_patches = l2_normalise(fine_patches.astype(np.float32))

    coarse_patches = coarse_map.reshape(-1, coarse_map.shape[-1]) @ coarse_proj
    coarse_patches = l2_normalise(coarse_patches.astype(np.float32))

    return {
        "global": global_feat.astype(np.float32),
        "fine_patches": fine_patches.astype(np.float32),
        "coarse_patches": coarse_patches.astype(np.float32),
    }


def knn_distance_single(query: np.ndarray, bank: np.ndarray, k: int) -> float:
    if bank.size == 0:
        return 1.0

    k = min(k, bank.shape[0])
    sims = bank @ query
    topk = np.partition(sims, -k)[-k:]
    return float(1.0 - topk.mean())


def knn_distance_batch(queries: np.ndarray, bank: np.ndarray, k: int) -> np.ndarray:
    if bank.size == 0:
        return np.ones((queries.shape[0],), dtype=np.float32)

    k = min(k, bank.shape[0])
    sims = queries @ bank.T
    topk = np.partition(sims, sims.shape[1] - k, axis=1)[:, -k:]
    return (1.0 - topk.mean(axis=1)).astype(np.float32)


def zscore(value: float, mean: float, std: float) -> float:
    return float((value - mean) / max(std, EPS))


def score_from_z(z: float, start: float = 0.5, end: float = 3.0) -> float:
    return float(np.clip((z - start) / max(end - start, EPS), 0.0, 1.0))


def normalise_with_thresholds(value: float, moderate: float, high: float) -> float:
    if high <= moderate:
        high = moderate + 1e-6
    return float(np.clip((value - moderate) / (high - moderate), 0.0, 1.0))


def humanise_species(species_key: str) -> str:
    return species_key.replace("_", " ")


def top_region_list(per_patch_z: np.ndarray, grid_size: int, top_n: int = 5) -> list[dict[str, Any]]:
    top_indices = np.argsort(per_patch_z)[::-1][:top_n]
    regions = []

    for idx in top_indices:
        row = int(idx // grid_size)
        col = int(idx % grid_size)
        regions.append(
            {
                "row": row,
                "col": col,
                "patch_zscore": round(float(per_patch_z[idx]), 2),
            }
        )

    return regions


def build_reason(
    species_key: str,
    global_score: float,
    global_z: float,
    fine_local_z: float,
    coarse_local_z: float,
    hotspot_fraction: float,
    cross_species_score: float,
    nearest_other_species: str | None,
    margin: float,
    confidence_penalty: float,
    label: str,
) -> str:
    species_name = humanise_species(species_key)
    parts: list[str] = []

    dominant_signal = max(
        [
            ("fine_local", fine_local_z),
            ("coarse_local", coarse_local_z),
            ("global", global_z),
        ],
        key=lambda x: x[1],
    )[0]

    if label == "low":
        return (
            f"Visual appearance is broadly consistent with healthy reference images for {species_name}. "
            f"No strong species-specific deviation was detected."
        )

    if dominant_signal in {"fine_local", "coarse_local"}:
        if max(fine_local_z, coarse_local_z) >= 2.3:
            parts.append(
                f"Several local image regions deviate clearly from healthy {species_name} reference patterns."
            )
        else:
            parts.append(
                f"Some local image regions show noticeable deviation from healthy {species_name} reference patterns."
            )

        if fine_local_z > coarse_local_z + 0.3:
            parts.append("The strongest signal comes from finer local texture and detail changes.")
        elif coarse_local_z > fine_local_z + 0.3:
            parts.append("The strongest signal comes from broader local structural irregularities.")

        if hotspot_fraction >= 0.20:
            parts.append("The suspicious pattern is distributed across multiple image regions.")
    elif dominant_signal == "global":
        parts.append(
            f"The overall visual appearance differs from the healthy reference distribution for {species_name}."
        )

    if cross_species_score >= 0.50 and nearest_other_species:
        parts.append(
            f"The representation is not strongly separated from another species, especially {humanise_species(nearest_other_species)}."
        )

    if confidence_penalty >= 0.40:
        parts.append("Prediction confidence is lower than ideal, which increases uncertainty in the judgement.")

    if margin < 0.0 and nearest_other_species:
        parts.append(
            f"The image is actually closer to {humanise_species(nearest_other_species)} than to the predicted species centroid."
        )

    if global_score >= 0.50 and dominant_signal != "global":
        parts.append("There is also some whole-image deviation from normal healthy appearance.")

    return " ".join(parts)


def save_anomaly_overlay(
    image_path: str,
    fine_patch_z: np.ndarray,
    coarse_patch_z: np.ndarray,
    fine_grid_size: int = FINE_GRID_SIZE,
    coarse_grid_size: int = COARSE_GRID_SIZE,
    overlay_threshold: float = 2.0,
) -> str | None:
    try:
        image = Image.open(image_path).convert("RGBA")
        width, height = image.size
        overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)

        def draw_grid_regions(
            patch_z: np.ndarray,
            grid_size: int,
            outline_colour: tuple[int, int, int, int],
            fill_colour: tuple[int, int, int, int],
        ) -> None:
            cell_w = width / grid_size
            cell_h = height / grid_size

            for idx, z_val in enumerate(patch_z):
                if float(z_val) < overlay_threshold:
                    continue

                row = idx // grid_size
                col = idx % grid_size

                x0 = int(col * cell_w)
                y0 = int(row * cell_h)
                x1 = int((col + 1) * cell_w)
                y1 = int((row + 1) * cell_h)

                draw.rectangle([x0, y0, x1, y1], fill=fill_colour, outline=outline_colour, width=2)

        draw_grid_regions(
            coarse_patch_z,
            coarse_grid_size,
            outline_colour=(255, 0, 0, 220),
            fill_colour=(255, 0, 0, 70),
        )

        draw_grid_regions(
            fine_patch_z,
            fine_grid_size,
            outline_colour=(255, 165, 0, 200),
            fill_colour=(255, 165, 0, 50),
        )

        combined = Image.alpha_composite(image, overlay).convert("RGB")
        output_path = OVERLAY_DIR / f"{Path(image_path).stem}_anomaly_overlay.jpg"
        combined.save(output_path, quality=95)

        return str(output_path)
    except Exception:
        return None


def compute_visual_anomaly(
    image_path: str,
    predicted_species: str,
    confidence: float | None = None,
) -> dict[str, Any]:
    bank = load_bank()
    species_bank = bank.get("species", {})

    if predicted_species not in species_bank:
        return {
            "visual_anomaly_flag": False,
            "visual_anomaly_score": 0.0,
            "visual_anomaly_label": "unknown",
            "visual_anomaly_zscore": None,
            "visual_anomaly_reason": "No healthy reference profile was available for this species.",
            "visual_anomaly_components": {},
            "visual_anomaly_hotspot_fraction": 0.0,
            "visual_anomaly_overlay_path": None,
            "visual_anomaly_top_regions": {
                "fine": [],
                "coarse": [],
            },
        }

    confidence = float(confidence) if confidence is not None else 0.5

    features = extract_features(image_path)
    global_feat = features["global"]
    fine_patches = features["fine_patches"]
    coarse_patches = features["coarse_patches"]

    species_entry = species_bank[predicted_species]

    global_bank = np.array(species_entry["global_bank"], dtype=np.float32)
    fine_patch_bank = np.array(species_entry["fine_patch_bank"], dtype=np.float32)
    coarse_patch_bank = np.array(species_entry["coarse_patch_bank"], dtype=np.float32)
    pred_centroid = np.array(species_entry["global_centroid"], dtype=np.float32)

    # Global branch
    global_dist = knn_distance_single(global_feat, global_bank, GLOBAL_K)
    global_z = zscore(
        global_dist,
        float(species_entry["global_train_knn_mean"]),
        float(species_entry["global_train_knn_std"]),
    )
    global_score = score_from_z(global_z)

    # Fine local branch
    fine_patch_dists = knn_distance_batch(fine_patches, fine_patch_bank, FINE_PATCH_K)
    fine_per_patch_z = (
        (fine_patch_dists - float(species_entry["fine_patch_train_knn_mean"]))
        / max(float(species_entry["fine_patch_train_knn_std"]), EPS)
    )

    fine_worst_count = max(1, int(np.ceil(0.15 * len(fine_patch_dists))))
    fine_top_mean = float(np.sort(fine_patch_dists)[-fine_worst_count:].mean())
    fine_local_z = zscore(
        fine_top_mean,
        float(species_entry["fine_patch_train_knn_mean"]),
        float(species_entry["fine_patch_train_knn_std"]),
    )
    fine_local_score = score_from_z(fine_local_z)

    # Coarse local branch
    coarse_patch_dists = knn_distance_batch(coarse_patches, coarse_patch_bank, COARSE_PATCH_K)
    coarse_per_patch_z = (
        (coarse_patch_dists - float(species_entry["coarse_patch_train_knn_mean"]))
        / max(float(species_entry["coarse_patch_train_knn_std"]), EPS)
    )

    coarse_worst_count = max(1, int(np.ceil(0.15 * len(coarse_patch_dists))))
    coarse_top_mean = float(np.sort(coarse_patch_dists)[-coarse_worst_count:].mean())
    coarse_local_z = zscore(
        coarse_top_mean,
        float(species_entry["coarse_patch_train_knn_mean"]),
        float(species_entry["coarse_patch_train_knn_std"]),
    )
    coarse_local_score = score_from_z(coarse_local_z)

    # Multi-scale local fusion
    local_score = 0.50 * fine_local_score + 0.50 * coarse_local_score

    fine_hotspot_fraction = float(np.mean(fine_per_patch_z >= float(species_entry["fine_local_moderate_z"])))
    coarse_hotspot_fraction = float(np.mean(coarse_per_patch_z >= float(species_entry["coarse_local_moderate_z"])))
    hotspot_fraction = 0.50 * fine_hotspot_fraction + 0.50 * coarse_hotspot_fraction

    fine_max_z = float(fine_per_patch_z.max()) if fine_per_patch_z.size > 0 else 0.0
    coarse_max_z = float(coarse_per_patch_z.max()) if coarse_per_patch_z.size > 0 else 0.0
    top_patch_z = max(
        float(np.sort(fine_per_patch_z)[-fine_worst_count:].mean()) if fine_per_patch_z.size > 0 else 0.0,
        float(np.sort(coarse_per_patch_z)[-coarse_worst_count:].mean()) if coarse_per_patch_z.size > 0 else 0.0,
    )
    max_patch_z = max(fine_max_z, coarse_max_z)

    # Adaptive threshold normalisation
    local_top_score = normalise_with_thresholds(
        top_patch_z,
        float(species_entry["local_top_moderate_z"]),
        float(species_entry["local_top_high_z"]),
    )
    hotspot_fraction_score = normalise_with_thresholds(
        hotspot_fraction,
        float(species_entry["hotspot_fraction_moderate"]),
        float(species_entry["hotspot_fraction_high"]),
    )
    max_patch_score = normalise_with_thresholds(
        max_patch_z,
        float(species_entry["local_max_moderate_z"]),
        float(species_entry["local_max_high_z"]),
    )

    local_severity = (
        0.50 * local_top_score
        + 0.30 * hotspot_fraction_score
        + 0.20 * max_patch_score
    )

    # Cross-species contrast
    pred_similarity = float(global_feat @ pred_centroid)
    nearest_other_species = None
    nearest_other_similarity = -1.0

    for species_name, entry in species_bank.items():
        if species_name == predicted_species:
            continue
        other_centroid = np.array(entry["global_centroid"], dtype=np.float32)
        sim = float(global_feat @ other_centroid)
        if sim > nearest_other_similarity:
            nearest_other_similarity = sim
            nearest_other_species = species_name

    margin = pred_similarity - nearest_other_similarity
    cross_species_score = float(np.clip((0.10 - margin) / 0.10, 0.0, 1.0))

    # Confidence penalty
    confidence_penalty = float(np.clip(1.0 - confidence, 0.0, 1.0))

    # Final fusion
    final_score = (
        0.40 * coarse_local_score
        + 0.25 * fine_local_score
        + 0.15 * global_score
        + 0.10 * confidence_penalty
        + 0.10 * cross_species_score
    )

    # Reinforcement from local severity
    final_score += 0.08 * local_severity

    # Extra reinforcement if both local branches agree strongly
    if fine_local_z >= float(species_entry["fine_local_moderate_z"]) and coarse_local_z >= float(species_entry["coarse_local_moderate_z"]):
        final_score += 0.08

    final_score = float(np.clip(final_score, 0.0, 1.0))

    # Adaptive label logic
    high_score_threshold = float(species_entry["final_score_high_threshold"])
    moderate_score_threshold = float(species_entry["final_score_moderate_threshold"])

    fine_local_high_z = float(species_entry["fine_local_high_z"])
    fine_local_moderate_z = float(species_entry["fine_local_moderate_z"])
    coarse_local_high_z = float(species_entry["coarse_local_high_z"])
    coarse_local_moderate_z = float(species_entry["coarse_local_moderate_z"])

    hotspot_fraction_high = float(species_entry["hotspot_fraction_high"])
    hotspot_fraction_moderate = float(species_entry["hotspot_fraction_moderate"])

    if (
            final_score >= max(0.72, high_score_threshold)
            or (
            fine_local_z >= fine_local_high_z
            and coarse_local_z >= coarse_local_moderate_z
            and hotspot_fraction >= max(0.12, hotspot_fraction_moderate)
    )
    ):
        label = "high"
        flag = True
    elif (
            final_score >= max(0.38, moderate_score_threshold)
            or fine_local_z >= fine_local_moderate_z
            or coarse_local_z >= coarse_local_moderate_z
            or hotspot_fraction >= hotspot_fraction_moderate
    ):
        label = "moderate"
        flag = True
    else:
        label = "low"
        flag = False

    reason = build_reason(
        species_key=predicted_species,
        global_score=global_score,
        global_z=global_z,
        fine_local_z=fine_local_z,
        coarse_local_z=coarse_local_z,
        hotspot_fraction=hotspot_fraction,
        cross_species_score=cross_species_score,
        nearest_other_species=nearest_other_species,
        margin=margin,
        confidence_penalty=confidence_penalty,
        label=label,
    )

    overlay_path = save_anomaly_overlay(
        image_path=image_path,
        fine_patch_z=fine_per_patch_z,
        coarse_patch_z=coarse_per_patch_z,
        fine_grid_size=FINE_GRID_SIZE,
        coarse_grid_size=COARSE_GRID_SIZE,
        overlay_threshold=min(fine_local_moderate_z, coarse_local_moderate_z),
    )

    return {
        "visual_anomaly_flag": flag,
        "visual_anomaly_score": round(float(final_score), 2),
        "visual_anomaly_label": label,
        "visual_anomaly_zscore": round(float(max(global_z, fine_local_z, coarse_local_z)), 2),
        "visual_anomaly_reason": reason,
        "visual_anomaly_components": {
            "global_score": round(float(global_score), 3),
            "global_zscore": round(float(global_z), 3),
            "fine_local_score": round(float(fine_local_score), 3),
            "fine_local_zscore": round(float(fine_local_z), 3),
            "coarse_local_score": round(float(coarse_local_score), 3),
            "coarse_local_zscore": round(float(coarse_local_z), 3),
            "local_severity": round(float(local_severity), 3),
            "hotspot_fraction_score": round(float(hotspot_fraction_score), 3),
            "top_patch_score": round(float(local_top_score), 3),
            "max_patch_score": round(float(max_patch_score), 3),
            "confidence_penalty": round(float(confidence_penalty), 3),
            "cross_species_score": round(float(cross_species_score), 3),
            "cross_species_margin": round(float(margin), 3),
        },
        "visual_anomaly_hotspot_fraction": round(float(hotspot_fraction), 3),
        "visual_anomaly_overlay_path": overlay_path,
        "visual_anomaly_top_regions": {
            "fine": top_region_list(fine_per_patch_z, FINE_GRID_SIZE, top_n=5),
            "coarse": top_region_list(coarse_per_patch_z, COARSE_GRID_SIZE, top_n=5),
        },
    }