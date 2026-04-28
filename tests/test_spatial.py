from project.src.services.spatial import haversine_km, count_within_radius


def test_haversine_zero_distance():
    assert haversine_km(54.9783, -1.6178, 54.9783, -1.6178) == 0


def test_count_within_radius():
    points = [
        (54.9783, -1.6178),
        (55.0000, -1.6000),
        (51.5074, -0.1278),
    ]

    result = count_within_radius(54.9783, -1.6178, points, 10)

    assert result == 2