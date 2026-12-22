from dataclasses import asdict, dataclass


@dataclass
class RiskResult:
    impact: int
    likelihood: int
    risk_score: int
    risk_level: str
    rationale: str
    recommended_actions: list[str]

    def to_dict(self):
        return asdict(self)


def assess_risk(
    impact: int,
    likelihood: int,
    rationale: str = "",
) -> RiskResult:
    """
    Calculate an illustrative inherent AI risk score.

    Impact and likelihood are assessed on a 1-10 scale.
    Score is normalized to 0-100.
    """
    if not 1 <= impact <= 10:
        raise ValueError("Impact must be between 1 and 10.")

    if not 1 <= likelihood <= 10:
        raise ValueError("Likelihood must be between 1 and 10.")

    score = impact * likelihood

    if score >= 70:
        level = "High"
        actions = [
            "Require formal human risk review.",
            "Document mitigation controls before deployment.",
            "Establish continuous monitoring and incident escalation.",
            "Restrict deployment until approval is recorded.",
        ]
    elif score >= 40:
        level = "Medium"
        actions = [
            "Document identified risks and mitigation measures.",
            "Assign a risk owner.",
            "Schedule periodic monitoring and reassessment.",
        ]
    else:
        level = "Low"
        actions = [
            "Maintain basic governance documentation.",
            "Review risk when intended use or data changes.",
        ]

    return RiskResult(
        impact=impact,
        likelihood=likelihood,
        risk_score=score,
        risk_level=level,
        rationale=rationale.strip() or "No additional rationale provided.",
        recommended_actions=actions,
    )
