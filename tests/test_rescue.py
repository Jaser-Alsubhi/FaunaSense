from project.src.services.rescue import (
    build_google_directions_url,
    get_nearby_rescues,
    should_show_rescues,
)


def test_high_risk_triggers_rescue():
    assert should_show_rescues("high_risk", False, "typical") is True


def test_visual_anomaly_triggers_rescue():
    assert should_show_rescues("normal", True, "typical") is True


def test_unusual_spatial_triggers_rescue():
    assert should_show_rescues("normal", False, "unusual") is True


def test_normal_case_no_rescue():
    assert should_show_rescues("normal", False, "typical") is False


def test_google_directions_url_contains_coordinates():
    url = build_google_directions_url(54.9783, -1.6178, 55.1270, -1.5080)

    assert "origin=54.9783,-1.6178" in url
    assert "destination=55.127,-1.508" in url
    assert "travelmode=driving" in url


def test_nearby_rescues_returns_limited_sorted_results():
    rescues = get_nearby_rescues(54.9783, -1.6178, limit=3, max_distance_km=100)

    assert len(rescues) <= 3
    assert rescues[0]["distance_km"] <= rescues[-1]["distance_km"]
    assert "directions_url" in rescues[0]