import pytest

from app.governance.risk_engine import assess_risk


def test_low_risk_classification():
    result = assess_risk(2, 3)
    assert result.risk_score == 6
    assert result.risk_level == "Low"


def test_medium_risk_classification():
    result = assess_risk(5, 9)
    assert result.risk_score == 45
    assert result.risk_level == "Medium"


def test_high_risk_classification():
    result = assess_risk(9, 9)
    assert result.risk_score == 81
    assert result.risk_level == "High"


def test_boundary_classification():
    assert assess_risk(4, 10).risk_level == "Medium"
    assert assess_risk(7, 10).risk_level == "High"


@pytest.mark.parametrize("impact,likelihood", [
    (0, 5), (11, 5), (5, 0), (5, 11)
])
def test_invalid_scores_are_rejected(impact, likelihood):
    with pytest.raises(ValueError):
        assess_risk(impact, likelihood)


def test_recommended_actions_are_provided():
    result = assess_risk(9, 9)
    assert len(result.recommended_actions) >= 3


def test_rationale_is_preserved():
    result = assess_risk(5, 5, "Sensitive personal data.")
    assert result.rationale == "Sensitive personal data."
