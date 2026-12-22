import pytest

from app.monitoring.drift import calculate_psi, monitor_features


def test_identical_distributions_have_low_drift():
    data = list(range(100))

    result = calculate_psi(data, data)

    assert result["psi_score"] == 0
    assert result["drift_level"] == "Low"


def test_significant_distribution_shift_detected():
    reference = [float(value) for value in range(100)]
    current = [float(value + 500) for value in range(100)]

    result = calculate_psi(reference, current)

    assert result["psi_score"] > 0.25
    assert result["drift_level"] == "High"


def test_monitor_multiple_features():
    reference = {
        "income": list(range(100)),
        "age": list(range(20, 120)),
    }
    current = {
        "income": list(range(100)),
        "age": list(range(20, 120)),
    }

    result = monitor_features(reference, current)

    assert result["features_monitored"] == 2
    assert result["overall_status"] == "Low"


def test_empty_dataset_rejected():
    with pytest.raises(ValueError):
        calculate_psi([], [1, 2, 3])


def test_non_finite_values_rejected():
    with pytest.raises(ValueError):
        calculate_psi([1, 2, float("nan")], [1, 2, 3])


def test_invalid_bin_count_rejected():
    with pytest.raises(ValueError):
        calculate_psi([1, 2, 3], [1, 2, 3], bins=1)


def test_mismatched_features_rejected():
    with pytest.raises(ValueError):
        monitor_features(
            {"income": [1, 2, 3]},
            {"age": [1, 2, 3]},
        )
