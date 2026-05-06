from __future__ import annotations

import math

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from project.src.database import get_db
from project.src.models import Encounter

router = APIRouter(prefix="/map", tags=["map"])


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    radius_km = 6371.0

    lat1_rad = math.radians(lat1)
    lon1_rad = math.radians(lon1)
    lat2_rad = math.radians(lat2)
    lon2_rad = math.radians(lon2)

    delta_lat = lat2_rad - lat1_rad
    delta_lon = lon2_rad - lon1_rad

    a = (
        math.sin(delta_lat / 2) ** 2
        + math.cos(lat1_rad)
        * math.cos(lat2_rad)
        * math.sin(delta_lon / 2) ** 2
    )

    c = 2 * math.asin(math.sqrt(a))
    return radius_km * c


@router.get("/encounters")
def get_encounters(
    lat: float = Query(54.9783),
    lon: float = Query(-1.6178),
    radius_km: float = Query(25.0),
    db: Session = Depends(get_db),
):
    encounters = db.query(Encounter).all()
    results = []

    for encounter in encounters:
        distance_km = haversine_km(
            lat,
            lon,
            encounter.lat,
            encounter.lon,
        )

        if distance_km > radius_km:
            continue

        analysis = encounter.analysis
        predictions = sorted(encounter.predictions, key=lambda p: p.rank)
        top_prediction = predictions[0] if predictions else None

        results.append(
            {
                "id": encounter.id,
                "lat": encounter.lat,
                "lon": encounter.lon,
                "distance_km": round(distance_km, 2),
                "created_at": encounter.created_at.isoformat()
                if encounter.created_at
                else None,
                "status": analysis.decision_label if analysis else "unknown",
                "confidence": top_prediction.confidence if top_prediction else None,
                "species": top_prediction.species_name if top_prediction else "Unknown",
            }
        )

    results.sort(key=lambda item: item["distance_km"])
    return results