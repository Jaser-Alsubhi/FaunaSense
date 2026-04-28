from project.src.services.spatial import assign_spatial_status


def test_spatial_status_uncertain_when_records_are_low():
    metrics = {
        "nearest_occurrence_km": 5,
        "records_within_25km": 2,
        "total_records_used": 5,
    }

    result = assign_spatial_status(metrics)

    assert result["spatial_status"] == "uncertain"


def test_spatial_status_typical_when_near_occurrence():
    metrics = {
        "nearest_occurrence_km": 5,
        "records_within_25km": 3,
        "total_records_used": 100,
    }

    result = assign_spatial_status(metrics)

    assert result["spatial_status"] == "typical"


def test_spatial_status_unusual_when_far_and_sparse():
    metrics = {
        "nearest_occurrence_km": 100,
        "records_within_25km": 0,
        "total_records_used": 100,
    }

    result = assign_spatial_status(metrics)

    assert result["spatial_status"] == "unusual"