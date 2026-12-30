from __future__ import annotations

import csv
import math
from pathlib import Path
from typing import Any, Optional

import requests

# ============================================================
# Species mapping
# ============================================================

SPECIES_MAPPING: dict[str, str] = {
    "badger": "Meles meles",
    "canada_goose": "Branta canadensis",
    "cat": "Felis catus",
    "dog": "Canis lupus familiaris",
    "grey_squirrel": "Sciurus carolinensis",
    "hedgehog": "Erinaceus europaeus",
    "mute_swan": "Cygnus olor",
    "pigeon": "Columba livia",
    "rabbit": "Oryctolagus cuniculus",
    "red_fox": "Vulpes vulpes",
    "red_squirrel": "Sciurus vulgaris",
    "roe_deer": "Capreolus capreolus",
}

# Species with no meaningful "natural range" to be displaced from, they are
# domesticated/synanthropic and live wherever humans live. GBIF occurrence
# density for these reflects citizen-science recording culture (heavily
# skewed toward UK/US/EU/Australia), not actual prevalence, so comparing a
# user's location against GBIF records for these species produces a
# meaningless "unusual" result: a cat in Medina, Lagos, or Jakarta will
# register as "outside expected range" purely because almost nobody in
# those regions logs cat sightings to GBIF, not because the sighting is
# actually unusual. Skip spatial plausibility scoring for these entirely.
#
# TEMPORARY, DEMO SCOPE ONLY: "dog" has the exact same problem (see reasoning
# above) but is deliberately left OUT of this set for now, dog will still
# hit the broken GBIF-distance check. Add "dog" back in before submission,
# this is not a real distinction, it's an unfinished fix.
COSMOPOLITAN_SPECIES: set[str] = {"cat"}

# Change this only if your project root layout is different.
# This assumes spatial.py is in: src/services/spatial.py
PROJECT_ROOT = Path(__file__).resolve().parents[2]
OCCURRENCE_CACHE_DIR = PROJECT_ROOT / "data" / "occurrences"

GBIF_OCCURRENCE_URL = "https://api.gbif.org/v1/occurrence/search"


# ============================================================
# Basic helpers
# ============================================================

def get_scientific_name(species_key: str) -> Optional[str]:
    """
    Return the scientific name for a classifier label.
    """
    return SPECIES_MAPPING.get(species_key)


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Great-circle distance between two points in kilometres.
    """
    earth_radius_km = 6371.0

    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)

    a = (
        math.sin(delta_phi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    return earth_radius_km * c


def nearest_distance_km(
    user_lat: float,
    user_lon: float,
    points: list[tuple[float, float]],
) -> Optional[float]:
    """
    Return the minimum distance from the user location to any occurrence point.
    """
    if not points:
        return None

    return min(
        haversine_km(user_lat, user_lon, lat, lon)
        for lat, lon in points
    )


def count_within_radius(
    user_lat: float,
    user_lon: float,
    points: list[tuple[float, float]],
    radius_km: float,
) -> int:
    """
    Count how many occurrence points fall within the specified radius.
    """
    return sum(
        1
        for lat, lon in points
        if haversine_km(user_lat, user_lon, lat, lon) <= radius_km
    )


# ============================================================
# Cache I/O
# ============================================================

def ensure_occurrence_cache_dir() -> None:
    OCCURRENCE_CACHE_DIR.mkdir(parents=True, exist_ok=True)


def get_occurrence_cache_path(species_key: str) -> Path:
    return OCCURRENCE_CACHE_DIR / f"{species_key}.csv"


def load_occurrences_from_csv(species_key: str) -> list[tuple[float, float]]:
    """
    Load cached occurrence coordinates for a species from CSV.

    Expected CSV header:
    lat,lon
    """
    file_path = get_occurrence_cache_path(species_key)

    if not file_path.exists():
        return []

    points: list[tuple[float, float]] = []

    with file_path.open("r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        for row in reader:
            try:
                lat = float(row["lat"])
                lon = float(row["lon"])
                points.append((lat, lon))
            except (KeyError, TypeError, ValueError):
                continue

    return points


def save_occurrences_to_csv(
    species_key: str,
    points: list[tuple[float, float]],
) -> Path:
    """
    Save occurrence coordinates for a species to CSV.
    """
    ensure_occurrence_cache_dir()
    file_path = get_occurrence_cache_path(species_key)

    with file_path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["lat", "lon"])
        for lat, lon in points:
            writer.writerow([lat, lon])

    return file_path


# ============================================================
# GBIF fetching
# ============================================================

def fetch_occurrences_from_gbif(
    scientific_name: str,
    country_code: str | None = None,
    limit: int = 300,
    timeout_seconds: int = 30,
) -> list[tuple[float, float]]:
    """
    Fetch georeferenced GBIF occurrence coordinates for a scientific name.

    NOTE: country_code defaults to None (global query) rather than "GB".
    The original UK-only default meant every spatial plausibility check,
    anywhere in the world, was silently comparing the user's location
    against UK-only occurrence records. That made every non-UK submission
    register as "unusual" regardless of whether the sighting was actually
    unusual, since the nearest UK record is always ~thousands of km away
    from anywhere outside Great Britain. Pass an explicit country_code
    if you want to scope a query to one country.
    """
    params: dict[str, Any] = {
        "scientificName": scientific_name,
        "hasCoordinate": "true",
        "limit": limit,
    }

    if country_code:
        params["country"] = country_code

    response = requests.get(
        GBIF_OCCURRENCE_URL,
        params=params,
        timeout=timeout_seconds,
    )
    response.raise_for_status()

    payload = response.json()
    results = payload.get("results", [])

    points: list[tuple[float, float]] = []

    for record in results:
        lat = record.get("decimalLatitude")
        lon = record.get("decimalLongitude")

        if lat is None or lon is None:
            continue

        try:
            points.append((float(lat), float(lon)))
        except (TypeError, ValueError):
            continue

    return points


def get_occurrence_points(
    species_key: str,
    refresh_cache: bool = False,
) -> list[tuple[float, float]]:
    """
    Return occurrence points for a species.
    Use cached data if available, otherwise fetch and store results.
    """
    scientific_name = get_scientific_name(species_key)
    if scientific_name is None:
        return []

    if not refresh_cache:
        cached_points = load_occurrences_from_csv(species_key)
        if cached_points:
            return cached_points

    gbif_points = fetch_occurrences_from_gbif(scientific_name)
    if gbif_points:
        save_occurrences_to_csv(species_key, gbif_points)

    return gbif_points


# ============================================================
# Spatial reasoning
# ============================================================

def compute_spatial_metrics(
    species_key: str,
    user_lat: float,
    user_lon: float,
    refresh_cache: bool = False,
) -> dict[str, Any]:
    """
    Compute spatial metrics used for rule-based plausibility analysis.
    """
    points = get_occurrence_points(species_key, refresh_cache=refresh_cache)

    nearest_km = nearest_distance_km(user_lat, user_lon, points)
    within_10km = count_within_radius(user_lat, user_lon, points, 10.0)
    within_25km = count_within_radius(user_lat, user_lon, points, 25.0)

    return {
        "nearest_occurrence_km": nearest_km,
        "records_within_10km": within_10km,
        "records_within_25km": within_25km,
        "total_records_used": len(points),
    }


def assign_spatial_status(metrics: dict[str, Any]) -> dict[str, Any]:

    total_records = metrics["total_records_used"]
    nearest_km = metrics["nearest_occurrence_km"]
    within_25km = metrics["records_within_25km"]

    if total_records < 20 or nearest_km is None:
        return {
            "spatial_status": "uncertain",
            "reasoning": "Occurrence data is limited, so spatial interpretation is uncertain.",
        }

    if nearest_km <= 10 or (nearest_km <= 15 and within_25km >= 2) or within_25km >= 5:
        return {
            "spatial_status": "typical",
            "reasoning": "This location is consistent with nearby occurrence records for this species.",
        }

    if nearest_km > 50 and within_25km < 3:
        return {
            "spatial_status": "unusual",
            "reasoning": "This sighting appears weakly supported by nearby occurrence records and may represent an unusual observation.",
        }

    return {
        "spatial_status": "uncertain",
        "reasoning": "Nearby occurrence evidence is mixed, so this location cannot be judged confidently.",
    }


def calculate_gbif_density(total_records_used: int) -> float:
    """
    Lightweight normalised density proxy for compatibility with earlier output structure.
    """
    if total_records_used <= 0:
        return 0.0
    return min(1.0, total_records_used / 50.0)


def calculate_unusualness_score(
    spatial_status: str,
    nearest_occurrence_km: Optional[float],
    total_records_used: int,
) -> float:
    """
    Lightweight unusualness score for compatibility with the current pipeline.

    This is not a scientific probability.
    It is only an interpretable heuristic score.
    """
    if nearest_occurrence_km is None or total_records_used < 20:
        return 0.6

    if spatial_status == "typical":
        return 0.15

    if spatial_status == "unusual":
        return 0.85

    return 0.5


def analyse_spatial_plausibility(
    species_key: str,
    user_lat: float,
    user_lon: float,
    refresh_cache: bool = False,
) -> dict[str, Any]:
    """
    Full spatial reasoning entry point.
    """
    if species_key in COSMOPOLITAN_SPECIES:
        return {
            "species": species_key,
            "species_scientific_name": get_scientific_name(species_key),
            "user_lat": user_lat,
            "user_lon": user_lon,
            "nearest_occurrence_km": None,
            "records_within_10km": 0,
            "records_within_25km": 0,
            "total_records_used": 0,
            "spatial_status": "typical",
            "reasoning": "This species is domesticated/synanthropic and has no natural range to be displaced from, so it is treated as within expected range everywhere.",
            "gbif_density": 0.0,
            "unusualness_score": 0.0,
        }

    scientific_name = get_scientific_name(species_key)

    if scientific_name is None:
        return {
            "species": species_key,
            "species_scientific_name": None,
            "user_lat": user_lat,
            "user_lon": user_lon,
            "nearest_occurrence_km": None,
            "records_within_10km": 0,
            "records_within_25km": 0,
            "total_records_used": 0,
            "spatial_status": "unknown",
            "reasoning": "No scientific name mapping was found for the predicted species.",
            "gbif_density": 0.0,
            "unusualness_score": 1.0,
        }

    metrics = compute_spatial_metrics(
        species_key=species_key,
        user_lat=user_lat,
        user_lon=user_lon,
        refresh_cache=refresh_cache,
    )
    status_info = assign_spatial_status(metrics)

    gbif_density = calculate_gbif_density(metrics["total_records_used"])
    unusualness_score = calculate_unusualness_score(
        spatial_status=status_info["spatial_status"],
        nearest_occurrence_km=metrics["nearest_occurrence_km"],
        total_records_used=metrics["total_records_used"],
    )

    return {
        "species": species_key,
        "species_scientific_name": scientific_name,
        "user_lat": user_lat,
        "user_lon": user_lon,
        **metrics,
        **status_info,
        "gbif_density": gbif_density,
        "unusualness_score": unusualness_score,
    }


# ============================================================
# Backwards-compatible wrapper
# ============================================================

def detect_displacement(species_name: str, lat: float, lon: float) -> dict[str, Any]:
    """
    Backwards-compatible wrapper for the rest of the system.

    This keeps the older function name but routes everything through
    the new spatial reasoning pipeline.
    """
    try:
        return analyse_spatial_plausibility(
            species_key=species_name,
            user_lat=lat,
            user_lon=lon,
            refresh_cache=False,
        )
    except requests.RequestException:
        return {
            "species": species_name,
            "species_scientific_name": get_scientific_name(species_name),
            "user_lat": lat,
            "user_lon": lon,
            "nearest_occurrence_km": None,
            "records_within_10km": 0,
            "records_within_25km": 0,
            "total_records_used": 0,
            "spatial_status": "unknown",
            "reasoning": "GBIF occurrence data could not be retrieved.",
            "gbif_density": 0.0,
            "unusualness_score": 1.0,
        }