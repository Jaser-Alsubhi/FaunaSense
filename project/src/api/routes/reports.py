from __future__ import annotations

import os
import uuid
from typing import List

from fastapi import APIRouter, UploadFile, File, Form, Depends
from sqlalchemy.orm import Session

from project.src.database import get_db
from project.src.models import Encounter, Prediction, AnalysisResult
from project.src.services.inference import predict_species
from project.src.services.spatial import detect_displacement
from project.src.services.anomaly import compute_visual_anomaly
from project.src.services.rescue import get_nearby_rescues, should_show_rescues

router = APIRouter(prefix="/reports", tags=["reports"])

UPLOAD_DIR = "data/uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


def run_prediction(image_path: str) -> List[dict]:
    return predict_species(image_path)


def interpret_confidence(confidence: float) -> str:
    if confidence >= 0.75:
        return "High confidence"
    if confidence >= 0.4:
        return "Moderate confidence"
    return "Low confidence"


def compute_decision(anomaly_flag: bool, anomaly_label: str, spatial_status: str) -> dict:
    if anomaly_flag and anomaly_label == "high":
        return {
            "label": "high_risk",
            "reason": "Strong visual anomaly detected from comparison with healthy species-specific reference patterns.",
        }

    if anomaly_flag and spatial_status == "unusual":
        return {
            "label": "high_risk",
            "reason": "Visual anomaly detected together with unusual geographic occurrence.",
        }

    if anomaly_flag:
        return {
            "label": "needs_caution",
            "reason": "Some visual anomaly detected, but not enough evidence for a high-risk decision.",
        }

    if spatial_status == "unusual":
        return {
            "label": "potential_displacement",
            "reason": "Species appears in an unusual geographic location.",
        }

    return {
        "label": "normal",
        "reason": "No visual anomaly or spatial irregularity detected.",
    }


@router.get("/users/{user_id}/encounters")
def get_user_encounters(user_id: int, db: Session = Depends(get_db)):
    # Fetch recent encounters submitted by this user
    encounters = (
        db.query(Encounter)
        .filter(Encounter.user_id == user_id)
        .order_by(Encounter.created_at.desc())
        .limit(10)
        .all()
    )

    results = []

    for encounter in encounters:
        # Get top prediction for dashboard display
        top_prediction = (
            db.query(Prediction)
            .filter(Prediction.encounter_id == encounter.id)
            .order_by(Prediction.rank.asc())
            .first()
        )

        # Get analysis result for encounter status
        analysis = (
            db.query(AnalysisResult)
            .filter(AnalysisResult.encounter_id == encounter.id)
            .first()
        )

        results.append(
            {
                "id": encounter.id,
                "species_name": top_prediction.species_name if top_prediction else "Unknown species",
                "confidence": top_prediction.confidence if top_prediction else None,
                "decision_label": analysis.decision_label if analysis else "pending",
                "anomaly_flag": analysis.anomaly_flag if analysis else False,
                "anomaly_score": analysis.anomaly_score if analysis else 0.0,
                "spatial_status": analysis.spatial_status if analysis else None,
                "created_at": encounter.created_at.isoformat(),
                "image_path": encounter.image_path,
            }
        )

    return results


@router.post("/upload")
async def upload_report(
    file: UploadFile = File(...),
    latitude: float = Form(...),
    longitude: float = Form(...),
    notes: str | None = Form(None),
    user_id: int | None = Form(None),
    db: Session = Depends(get_db),
):
    filename = f"{uuid.uuid4().hex}.jpg"
    file_path = os.path.join(UPLOAD_DIR, filename)

    with open(file_path, "wb") as f:
        f.write(await file.read())

    encounter = Encounter(
        user_id=user_id,
        image_path=file_path,
        lat=latitude,
        lon=longitude,
        notes=notes,
    )

    db.add(encounter)
    db.commit()
    db.refresh(encounter)

    predictions = run_prediction(file_path)

    for i, pred in enumerate(predictions):
        db.add(
            Prediction(
                encounter_id=encounter.id,
                rank=i + 1,
                species_name=pred["species_name"],
                confidence=pred["confidence"],
            )
        )

    top_prediction = predictions[0]

    visual_anomaly = compute_visual_anomaly(
        image_path=file_path,
        predicted_species=top_prediction["species_key"],
        confidence=top_prediction["confidence"],
    )

    spatial_result = detect_displacement(
        top_prediction["species_key"],
        latitude,
        longitude,
    )

    decision = compute_decision(
        visual_anomaly["visual_anomaly_flag"],
        visual_anomaly["visual_anomaly_label"],
        spatial_result["spatial_status"],
    )

    show_rescues = should_show_rescues(
        decision_label=decision["label"],
        visual_anomaly_flag=visual_anomaly["visual_anomaly_flag"],
        spatial_status=spatial_result["spatial_status"],
    )

    rescues = (
        get_nearby_rescues(
            user_lat=latitude,
            user_lon=longitude,
            limit=5,
        )
        if show_rescues
        else []
    )

    db.add(
        AnalysisResult(
            encounter_id=encounter.id,
            anomaly_flag=visual_anomaly["visual_anomaly_flag"],
            anomaly_score=visual_anomaly["visual_anomaly_score"],
            spatial_status=spatial_result["spatial_status"],
            gbif_density=spatial_result["gbif_density"],
            unusualness_score=spatial_result["unusualness_score"],
            decision_label=decision["label"],
            decision_reason=decision["reason"],
        )
    )

    db.commit()

    return {
        "encounter_id": encounter.id,
        "predictions": [
            {
                "species_name": pred["species_name"],
                "species_key": pred["species_key"],
                "confidence": pred["confidence"],
                "confidence_label": interpret_confidence(pred["confidence"]),
            }
            for pred in predictions
        ],
        "visual_anomaly_flag": visual_anomaly["visual_anomaly_flag"],
        "visual_anomaly_score": visual_anomaly["visual_anomaly_score"],
        "visual_anomaly_label": visual_anomaly["visual_anomaly_label"],
        "visual_anomaly_reason": visual_anomaly["visual_anomaly_reason"],
        "visual_anomaly_zscore": visual_anomaly["visual_anomaly_zscore"],
        "visual_anomaly_components": visual_anomaly["visual_anomaly_components"],
        "visual_anomaly_hotspot_fraction": visual_anomaly["visual_anomaly_hotspot_fraction"],
        "visual_anomaly_overlay_path": visual_anomaly["visual_anomaly_overlay_path"],
        "visual_anomaly_top_regions": visual_anomaly["visual_anomaly_top_regions"],

        # Old keys for frontend compatibility
        "anomaly_flag": visual_anomaly["visual_anomaly_flag"],
        "anomaly_score": visual_anomaly["visual_anomaly_score"],
        "anomaly_label": visual_anomaly["visual_anomaly_label"],
        "anomaly_reason": visual_anomaly["visual_anomaly_reason"],

        "spatial_status": spatial_result["spatial_status"],
        "spatial_reasoning": spatial_result["reasoning"],
        "gbif_density": spatial_result["gbif_density"],
        "unusualness_score": spatial_result["unusualness_score"],

        "decision_label": decision["label"],
        "decision_reason": decision["reason"],
        "show_rescues": show_rescues,
        "rescues": rescues,
    }