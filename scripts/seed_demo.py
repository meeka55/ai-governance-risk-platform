"""Populate the local database with clearly labelled synthetic demo records."""

from sqlalchemy import select

from app.db.database import SessionLocal
from app.models import (
    AISystem,
    AuditLog,
    GovernanceReview,
    ModelCard,
    MonitoringSnapshot,
    RiskAssessment,
)

DEMO_SYSTEMS = [
    {
        "name": "Loan Eligibility Assessment AI",
        "description": "Synthetic AI system that supports preliminary loan eligibility assessments.",
        "owner": "AI Risk Team",
        "department": "Risk",
        "intended_use": "Support loan officers by prioritising applications for human review.",
        "model_type": "Gradient Boosting Classifier",
        "data_sensitivity": "confidential",
        "deployment_status": "pilot",
        "risk": (8, 9, "High-impact financial decisions require explainability, bias monitoring, and human approval."),
        "review": ("Governance Review Team", "pending", "Pending review of fairness evidence and human oversight controls."),
        "monitoring": ("High", 0.31, "application_income"),
        "model_card": {
            "model_name": "Loan Eligibility Classifier",
            "model_version": "1.2.0",
            "training_data": "Synthetic historical loan application dataset for demonstration.",
            "evaluation_metrics": {
                "accuracy": 0.91,
                "precision": 0.89,
                "recall": 0.87,
                "f1_score": 0.88,
            },
            "limitations": "Synthetic demonstration metrics. Performance may vary across populations and economic conditions.",
            "ethical_considerations": "Assess demographic fairness, explain individual outcomes, and require human review before adverse decisions.",
        },
    },
    {
        "name": "Customer Support Assistant",
        "description": "Synthetic conversational assistant for answering customer support questions.",
        "owner": "Customer Experience AI Team",
        "department": "Customer Experience",
        "intended_use": "Provide draft responses and help customers navigate support information.",
        "model_type": "Large Language Model",
        "data_sensitivity": "internal",
        "deployment_status": "production",
        "risk": (6, 7, "Incorrect responses could mislead customers or expose sensitive information."),
        "review": ("Responsible AI Committee", "approved", "Approved for assisted responses with escalation and human review controls."),
        "monitoring": ("Moderate", 0.16, "query_embedding"),
        "model_card": {
            "model_name": "Support Assistant LLM",
            "model_version": "2.0.1",
            "training_data": "Synthetic support knowledge base and curated demonstration prompts.",
            "evaluation_metrics": {
                "response_relevance": 0.93,
                "groundedness": 0.89,
                "safety_pass_rate": 0.96,
            },
            "limitations": "May produce inaccurate or incomplete answers and may not understand every customer context.",
            "ethical_considerations": "Disclose AI assistance, avoid unnecessary personal data, apply prompt-injection safeguards, and provide human escalation.",
        },
    },
    {
        "name": "Predictive Equipment Maintenance AI",
        "description": "Synthetic predictive maintenance model for estimating equipment failure risk.",
        "owner": "Industrial Analytics Team",
        "department": "Operations",
        "intended_use": "Help maintenance teams prioritise equipment inspections using sensor data.",
        "model_type": "Random Forest Regressor",
        "data_sensitivity": "internal",
        "deployment_status": "development",
        "risk": (3, 4, "Incorrect predictions may cause inefficient maintenance scheduling or missed inspections."),
        "review": ("Model Risk Reviewer", "approved", "Approved for decision support with routine performance monitoring."),
        "monitoring": ("Low", 0.04, "vibration_level"),
        "model_card": {
            "model_name": "Equipment Failure Predictor",
            "model_version": "0.9.0",
            "training_data": "Synthetic equipment telemetry and maintenance history.",
            "evaluation_metrics": {
                "mae": 0.12,
                "rmse": 0.18,
                "r2_score": 0.86,
            },
            "limitations": "Synthetic evaluation results; sensor faults and unseen operating conditions may reduce reliability.",
            "ethical_considerations": "Use predictions as maintenance support, retain manual inspection procedures, and monitor sensor quality.",
        },
    },
]


def risk_level(score: int) -> str:
    if score >= 70:
        return "High"
    if score >= 40:
        return "Medium"
    return "Low"


def seed():
    created = {
        "systems": 0,
        "risk_assessments": 0,
        "model_cards": 0,
        "reviews": 0,
        "monitoring_snapshots": 0,
        "audit_logs": 0,
    }

    with SessionLocal() as db:
        for item in DEMO_SYSTEMS:
            system = db.scalar(
                select(AISystem).where(AISystem.name == item["name"])
            )

            if system is None:
                system = AISystem(
                    name=item["name"],
                    description=item["description"],
                    owner=item["owner"],
                    department=item["department"],
                    intended_use=item["intended_use"],
                    model_type=item["model_type"],
                    data_sensitivity=item["data_sensitivity"],
                    deployment_status=item["deployment_status"],
                )
                db.add(system)
                db.flush()
                created["systems"] += 1

                db.add(AuditLog(
                    entity_type="ai_system",
                    entity_id=system.id,
                    action="demo_system_created",
                    actor="demo_seed",
                    details={"synthetic": True, "system_name": system.name},
                ))
                created["audit_logs"] += 1

            if not system.risk_assessments:
                impact, likelihood, rationale = item["risk"]
                score = impact * likelihood
                db.add(RiskAssessment(
                    ai_system_id=system.id,
                    impact_score=impact,
                    likelihood_score=likelihood,
                    risk_score=score,
                    risk_level=risk_level(score),
                    rationale=rationale,
                    framework="NIST AI RMF",
                ))
                created["risk_assessments"] += 1

            if system.model_card is None:
                db.add(ModelCard(
                    ai_system_id=system.id,
                    **item["model_card"],
                ))
                created["model_cards"] += 1

            if not system.reviews:
                reviewer, decision, comments = item["review"]
                db.add(GovernanceReview(
                    ai_system_id=system.id,
                    reviewer=reviewer,
                    decision=decision,
                    comments=comments,
                ))
                created["reviews"] += 1

            if not db.scalars(
                select(MonitoringSnapshot).where(
                    MonitoringSnapshot.ai_system_id == system.id
                )
            ).first():
                status, psi_score, feature = item["monitoring"]
                db.add(MonitoringSnapshot(
                    ai_system_id=system.id,
                    overall_status=status,
                    results={
                        "synthetic_demo_data": True,
                        "overall_status": status,
                        "features": {
                            feature: {
                                "psi": psi_score,
                                "status": status,
                                "interpretation": (
                                    "Illustrative distribution-shift result; "
                                    "not a regulatory threshold or production measurement."
                                ),
                            }
                        },
                    },
                ))
                created["monitoring_snapshots"] += 1

        db.commit()

    print("Demo data seeding completed.")
    print("All records are synthetic and intended for demonstration.")
    for record_type, count in created.items():
        print(f"{record_type}: {count} created")


if __name__ == "__main__":
    seed()
