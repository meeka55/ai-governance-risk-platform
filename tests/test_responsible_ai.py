import pytest

from app.governance.responsible_ai import (
    demographic_parity,
    evaluate_model,
)


def test_model_performance_metrics():
    result = evaluate_model([1, 0, 1, 0], [1, 0, 1, 1])
    assert result["accuracy"] == 0.75
    assert result["recall"] == 1.0
    assert 0 <= result["f1_score"] <= 1


def test_demographic_parity():
    result = demographic_parity(
        [1, 1, 0, 0, 1, 0],
        ["A", "A", "A", "B", "B", "B"],
    )
    assert result["selection_rates"]["A"] == pytest.approx(2 / 3, abs=0.001)
    assert result["selection_rates"]["B"] == pytest.approx(1 / 3, abs=0.001)
    assert result["demographic_parity_difference"] == pytest.approx(0.3333)


def test_invalid_performance_inputs():
    with pytest.raises(ValueError):
        evaluate_model([1, 0], [1])


def test_invalid_fairness_inputs():
    with pytest.raises(ValueError):
        demographic_parity([1, 0], ["A", "A"])
