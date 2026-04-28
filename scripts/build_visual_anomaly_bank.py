import json
import sys
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from PIL import Image
from torchvision import models

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(PROJECT_ROOT))

from project.src.services.inference import CLASS_NAMES, DEVICE, IMAGE_TRANSFORM, MODEL_PATH  # noqa: E402

OUTPUT_PATH = PROJECT_ROOT / "artifacts_visual_anomaly_bank.json"
TRAIN_DIR = PROJECT_ROOT / "dataset" / "train"

EPS = 1e-8

FINE_GRID_SIZE = 12
COARSE_GRID_SIZE = 8

GLOBAL_PROJ_DIM = 256
FINE_PATCH_PROJ_DIM = 128
COARSE_PATCH_PROJ_DIM = 128

GLOBAL_PROJ_SEED = 2026
FINE_PATCH_PROJ_SEED = 2027
COARSE_PATCH_PROJ_SEED = 2028

MAX_GLOBAL_BANK_SAMPLES = 400
MAX_FINE_PATCH_BANK_SAMPLES = 2000
MAX_COARSE_PATCH_BANK_SAMPLES = 1500

GLOBAL_K = 5
FINE_PATCH_K = 5
COARSE_PATCH_K = 5


def l2_normalise(x: np.ndarray) -> np.ndarray:
    norm = np.linalg.norm(x, axis=-1, keepdims=True)
    return x / np.clip(norm, EPS, None)


def make_projection(in_dim: int, out_dim: int, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    matrix = rng.normal(0.0, 1.0 / np.sqrt(out_dim), size=(in_dim, out_dim))
    return matrix.astype(np.float32)


class ResNet50FeatureExtractor(nn.Module):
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
    backbone = ResNet50FeatureExtractor().to(DEVICE)
    backbone.eval()
    return backbone


def extract_features(
    backbone: ResNet50FeatureExtractor,
    image_path: Path,
    global_proj: np.ndarray,
    fine_patch_proj: np.ndarray,
    coarse_patch_proj: np.ndarray,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    image = Image.open(image_path).convert("RGB")
    x = IMAGE_TRANSFORM(image).unsqueeze(0).to(DEVICE)

    with torch.no_grad():
        global_raw, layer2_map, layer3_map = backbone(x)

        fine_map = F.adaptive_avg_pool2d(layer2_map, (FINE_GRID_SIZE, FINE_GRID_SIZE))
        coarse_map = F.adaptive_avg_pool2d(layer3_map, (COARSE_GRID_SIZE, COARSE_GRID_SIZE))

        fine_map = fine_map[0].permute(1, 2, 0).contiguous().cpu().numpy()
        coarse_map = coarse_map[0].permute(1, 2, 0).contiguous().cpu().numpy()
        global_raw = global_raw[0].cpu().numpy()

    global_feat = global_raw @ global_proj
    global_feat = l2_normalise(global_feat.astype(np.float32))

    fine_patches = fine_map.reshape(-1, fine_map.shape[-1]) @ fine_patch_proj
    fine_patches = l2_normalise(fine_patches.astype(np.float32))

    coarse_patches = coarse_map.reshape(-1, coarse_map.shape[-1]) @ coarse_patch_proj
    coarse_patches = l2_normalise(coarse_patches.astype(np.float32))

    return (
        global_feat.astype(np.float32),
        fine_patches.astype(np.float32),
        coarse_patches.astype(np.float32),
    )


def sample_rows(matrix: np.ndarray, max_rows: int, rng: np.random.Generator) -> np.ndarray:
    if matrix.shape[0] <= max_rows:
        return matrix
    indices = rng.choice(matrix.shape[0], size=max_rows, replace=False)
    return matrix[indices]


def self_knn_distances(matrix: np.ndarray, k: int) -> np.ndarray:
    n = matrix.shape[0]
    if n <= 1:
        return np.zeros((1,), dtype=np.float32)

    k_eff = min(k, n - 1)
    sims = matrix @ matrix.T
    np.fill_diagonal(sims, -np.inf)
    topk = np.partition(sims, sims.shape[1] - k_eff, axis=1)[:, -k_eff:]
    return (1.0 - topk.mean(axis=1)).astype(np.float32)


def percentile_float(values: np.ndarray, q: float) -> float:
    if values.size == 0:
        return 0.0
    return float(np.percentile(values, q))


def safe_stats(values: np.ndarray) -> tuple[float, float]:
    if values.size == 0:
        return 0.0, 1.0

    mean = float(values.mean())
    std = float(values.std() + 1e-6)

    if std < 1e-6:
        std = 1.0

    return mean, std


def compute_patch_zscores(dists: np.ndarray) -> np.ndarray:
    mean, std = safe_stats(dists)
    return (dists - mean) / max(std, EPS)


def main() -> None:
    backbone = load_backbone()
    rng = np.random.default_rng(42)

    probe_image = None

    for species in CLASS_NAMES:
        species_dir = TRAIN_DIR / species

        if not species_dir.exists():
            continue

        for image_path in species_dir.iterdir():
            if image_path.suffix.lower() in {".jpg", ".jpeg", ".png"}:
                probe_image = image_path
                break

        if probe_image is not None:
            break

    if probe_image is None:
        raise FileNotFoundError("No training images found to build the anomaly bank.")

    probe_img = Image.open(probe_image).convert("RGB")
    probe_x = IMAGE_TRANSFORM(probe_img).unsqueeze(0).to(DEVICE)

    with torch.no_grad():
        probe_global, probe_layer2, probe_layer3 = backbone(probe_x)

    global_proj = make_projection(
        probe_global.shape[1],
        GLOBAL_PROJ_DIM,
        GLOBAL_PROJ_SEED,
    )
    fine_patch_proj = make_projection(
        probe_layer2.shape[1],
        FINE_PATCH_PROJ_DIM,
        FINE_PATCH_PROJ_SEED,
    )
    coarse_patch_proj = make_projection(
        probe_layer3.shape[1],
        COARSE_PATCH_PROJ_DIM,
        COARSE_PATCH_PROJ_SEED,
    )

    bank: dict[str, dict] = {
        "meta": {
            "fine_grid_size": FINE_GRID_SIZE,
            "coarse_grid_size": COARSE_GRID_SIZE,
            "global_proj_dim": GLOBAL_PROJ_DIM,
            "fine_patch_proj_dim": FINE_PATCH_PROJ_DIM,
            "coarse_patch_proj_dim": COARSE_PATCH_PROJ_DIM,
            "global_proj_seed": GLOBAL_PROJ_SEED,
            "fine_patch_proj_seed": FINE_PATCH_PROJ_SEED,
            "coarse_patch_proj_seed": COARSE_PATCH_PROJ_SEED,
            "global_k": GLOBAL_K,
            "fine_patch_k": FINE_PATCH_K,
            "coarse_patch_k": COARSE_PATCH_K,
        },
        "species": {},
    }

    if not TRAIN_DIR.exists():
        raise FileNotFoundError(
            f"Training directory not found at {TRAIN_DIR}. "
            f"Update TRAIN_DIR in the bank builder."
        )

    for species in CLASS_NAMES:
        species_dir = TRAIN_DIR / species

        if not species_dir.exists():
            print(f"Skipping missing directory: {species_dir}")
            continue

        global_features = []
        fine_patch_features = []
        coarse_patch_features = []
        processed = 0

        for image_path in species_dir.iterdir():
            if image_path.suffix.lower() not in {".jpg", ".jpeg", ".png"}:
                continue

            try:
                global_feat, fine_patches, coarse_patches = extract_features(
                    backbone,
                    image_path,
                    global_proj,
                    fine_patch_proj,
                    coarse_patch_proj,
                )
                global_features.append(global_feat)
                fine_patch_features.append(fine_patches)
                coarse_patch_features.append(coarse_patches)
                processed += 1
            except Exception as exc:
                print(f"Skipping {image_path.name}: {exc}")

        if not global_features:
            print(f"No usable images found for {species}")
            continue

        global_matrix = np.stack(global_features)
        fine_patch_matrix = np.concatenate(fine_patch_features, axis=0)
        coarse_patch_matrix = np.concatenate(coarse_patch_features, axis=0)

        global_bank = sample_rows(global_matrix, MAX_GLOBAL_BANK_SAMPLES, rng)
        fine_patch_bank = sample_rows(
            fine_patch_matrix,
            MAX_FINE_PATCH_BANK_SAMPLES,
            rng,
        )
        coarse_patch_bank = sample_rows(
            coarse_patch_matrix,
            MAX_COARSE_PATCH_BANK_SAMPLES,
            rng,
        )

        global_centroid = l2_normalise(global_matrix.mean(axis=0, keepdims=True))[0]

        global_train_dists = self_knn_distances(global_bank, GLOBAL_K)
        fine_patch_train_dists = self_knn_distances(fine_patch_bank, FINE_PATCH_K)
        coarse_patch_train_dists = self_knn_distances(coarse_patch_bank, COARSE_PATCH_K)

        global_mean, global_std = safe_stats(global_train_dists)
        fine_patch_mean, fine_patch_std = safe_stats(fine_patch_train_dists)
        coarse_patch_mean, coarse_patch_std = safe_stats(coarse_patch_train_dists)

        fine_patch_train_z = compute_patch_zscores(fine_patch_train_dists)
        coarse_patch_train_z = compute_patch_zscores(coarse_patch_train_dists)

        fine_local_moderate_z = max(1.6, percentile_float(fine_patch_train_z, 90))
        fine_local_high_z = max(
            fine_local_moderate_z + 0.45,
            percentile_float(fine_patch_train_z, 97),
        )

        coarse_local_moderate_z = max(1.5, percentile_float(coarse_patch_train_z, 90))
        coarse_local_high_z = max(
            coarse_local_moderate_z + 0.40,
            percentile_float(coarse_patch_train_z, 97),
        )

        local_top_moderate_z = min(fine_local_moderate_z, coarse_local_moderate_z)
        local_top_high_z = min(fine_local_high_z, coarse_local_high_z)

        local_max_moderate_z = max(
            fine_local_moderate_z + 0.3,
            coarse_local_moderate_z + 0.3,
        )
        local_max_high_z = max(
            fine_local_high_z + 0.3,
            coarse_local_high_z + 0.3,
        )

        hotspot_fraction_moderate = 0.10
        hotspot_fraction_high = 0.25

        final_score_moderate_threshold = 0.38
        final_score_high_threshold = 0.72

        bank["species"][species] = {
            "num_images": processed,
            "global_centroid": global_centroid.tolist(),
            "global_bank": global_bank.tolist(),
            "fine_patch_bank": fine_patch_bank.tolist(),
            "coarse_patch_bank": coarse_patch_bank.tolist(),
            "global_train_knn_mean": global_mean,
            "global_train_knn_std": global_std,
            "fine_patch_train_knn_mean": fine_patch_mean,
            "fine_patch_train_knn_std": fine_patch_std,
            "coarse_patch_train_knn_mean": coarse_patch_mean,
            "coarse_patch_train_knn_std": coarse_patch_std,
            "fine_local_moderate_z": float(fine_local_moderate_z),
            "fine_local_high_z": float(fine_local_high_z),
            "coarse_local_moderate_z": float(coarse_local_moderate_z),
            "coarse_local_high_z": float(coarse_local_high_z),
            "local_top_moderate_z": float(local_top_moderate_z),
            "local_top_high_z": float(local_top_high_z),
            "local_max_moderate_z": float(local_max_moderate_z),
            "local_max_high_z": float(local_max_high_z),
            "hotspot_fraction_moderate": float(hotspot_fraction_moderate),
            "hotspot_fraction_high": float(hotspot_fraction_high),
            "final_score_moderate_threshold": float(final_score_moderate_threshold),
            "final_score_high_threshold": float(final_score_high_threshold),
        }

        print(
            f"{species}: {processed} images, "
            f"{global_bank.shape[0]} global refs, "
            f"{fine_patch_bank.shape[0]} fine refs, "
            f"{coarse_patch_bank.shape[0]} coarse refs"
        )

    OUTPUT_PATH.write_text(json.dumps(bank), encoding="utf-8")
    print(f"Saved visual anomaly bank to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()