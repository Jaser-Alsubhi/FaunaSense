import numpy as np
from pathlib import Path
import pytest

# Skip tests if model artifact is not available (CI environment)
MODEL_PATH = Path("artifacts_resnet_final_locked/resnet50_final_best.pth")

if not MODEL_PATH.exists():
    pytest.skip("Model artifact not available in CI.", allow_module_level=True)


from project.src.services.anomaly import (
    l2_normalise,
    zscore,
    score_from_z,
    normalise_with_thresholds,
)


def test_l2_normalise_unit_vector():
    vec = np.array([3.0, 4.0], dtype=np.float32)

    result = l2_normalise(vec)

    assert np.isclose(np.linalg.norm(result), 1.0)


def test_l2_normalise_handles_zero_vector():
    vec = np.array([0.0, 0.0], dtype=np.float32)

    result = l2_normalise(vec)

    assert not np.any(np.isnan(result))


def test_zscore_basic():
    assert zscore(10, 5, 5) == 1.0


def test_score_from_z_range():
    assert score_from_z(-5.0) == 0.0
    assert score_from_z(5.0) == 1.0


def test_normalise_with_thresholds_midpoint():
    result = normalise_with_thresholds(0.75, 0.5, 1.0)

    assert result == 0.5