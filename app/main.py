from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy.orm import Session

from app.db.database import Base, engine, get_db
from app.governance.risk_engine import assess_risk
from app.models import (
    AISystem,
    AuditLog,
    GovernanceReview,
    ModelCard,
    MonitoringSnapshot,
    RiskAssessment,
)
from app.schemas.governance import (
    AISystemCreate,
    AISystemRead,
    AuditLogRead,
    GovernanceReviewCreate,
    GovernanceReviewRead,
    ModelCardCreate,
    ModelCardRead,
    DriftMonitorCreate,
    MonitoringSnapshotRead,
    RiskAssessmentCreate,
    RiskAssessmentRead,
)
from app.services.audit import record_audit_event
from app.monitoring.drift import monitor_features


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="AI Governance & Risk Management Platform",
    description="A practical platform for AI system inventory, risk assessment and responsible AI oversight.",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/")
def root():
    return {
        "application": "AI Governance & Risk Management Platform",
        "status": "running",
        "version": "1.0.0",
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/systems", response_model=AISystemRead, status_code=201)
def create_system(payload: AISystemCreate, db: Session = Depends(get_db)):
    existing = db.query(AISystem).filter(AISystem.name == payload.name).first()
    if existing:
        raise HTTPException(status_code=409, detail="An AI system with this name already exists.")

    system = AISystem(**payload.model_dump())
    db.add(system)
    db.flush()

    record_audit_event(
        db, "ai_system", system.id, "system_registered",
        details={"name": system.name},
    )
    db.commit()
    db.refresh(system)
    return system


@app.get("/systems", response_model=list[AISystemRead])
def list_systems(db: Session = Depends(get_db)):
    return db.query(AISystem).order_by(AISystem.created_at.desc()).all()


@app.get("/systems/{system_id}", response_model=AISystemRead)
def get_system(system_id: int, db: Session = Depends(get_db)):
    system = db.get(AISystem, system_id)
    if not system:
        raise HTTPException(status_code=404, detail="AI system not found.")
    return system


@app.post(
    "/systems/{system_id}/risk-assessments",
    response_model=RiskAssessmentRead,
    status_code=201,
)
def create_risk_assessment(
    system_id: int,
    payload: RiskAssessmentCreate,
    db: Session = Depends(get_db),
):
    system = db.get(AISystem, system_id)
    if not system:
        raise HTTPException(status_code=404, detail="AI system not found.")

    result = assess_risk(
        payload.impact_score,
        payload.likelihood_score,
        payload.rationale,
    ).to_dict()

    assessment = RiskAssessment(
        ai_system_id=system_id,
        impact_score=result["impact"],
        likelihood_score=result["likelihood"],
        risk_score=result["risk_score"],
        risk_level=result["risk_level"],
        rationale=result["rationale"],
    )
    db.add(assessment)
    db.flush()

    record_audit_event(
        db, "risk_assessment", assessment.id, "risk_assessed",
        details={
            "ai_system_id": system_id,
            "risk_level": assessment.risk_level,
            "risk_score": assessment.risk_score,
        },
    )
    db.commit()
    db.refresh(assessment)
    return assessment


@app.get(
    "/systems/{system_id}/risk-assessments",
    response_model=list[RiskAssessmentRead],
)
def list_risk_assessments(system_id: int, db: Session = Depends(get_db)):
    if not db.get(AISystem, system_id):
        raise HTTPException(status_code=404, detail="AI system not found.")
    return (
        db.query(RiskAssessment)
        .filter(RiskAssessment.ai_system_id == system_id)
        .order_by(RiskAssessment.created_at.desc())
        .all()
    )


@app.post(
    "/systems/{system_id}/model-card",
    response_model=ModelCardRead,
    status_code=201,
)
def create_model_card(
    system_id: int,
    payload: ModelCardCreate,
    db: Session = Depends(get_db),
):
    system = db.get(AISystem, system_id)
    if not system:
        raise HTTPException(status_code=404, detail="AI system not found.")

    card = db.query(ModelCard).filter(ModelCard.ai_system_id == system_id).first()
    if card:
        for key, value in payload.model_dump().items():
            setattr(card, key, value)
        action = "model_card_updated"
    else:
        card = ModelCard(ai_system_id=system_id, **payload.model_dump())
        db.add(card)
        action = "model_card_created"

    db.flush()
    record_audit_event(
        db, "model_card", card.id, action,
        details={"ai_system_id": system_id, "model_name": card.model_name},
    )
    db.commit()
    db.refresh(card)
    return card


@app.get("/systems/{system_id}/model-card", response_model=ModelCardRead)
def get_model_card(system_id: int, db: Session = Depends(get_db)):
    if not db.get(AISystem, system_id):
        raise HTTPException(status_code=404, detail="AI system not found.")

    card = db.query(ModelCard).filter(ModelCard.ai_system_id == system_id).first()
    if not card:
        raise HTTPException(status_code=404, detail="Model card not found.")
    return card


@app.post(
    "/systems/{system_id}/reviews",
    response_model=GovernanceReviewRead,
    status_code=201,
)
def create_review(
    system_id: int,
    payload: GovernanceReviewCreate,
    db: Session = Depends(get_db),
):
    if not db.get(AISystem, system_id):
        raise HTTPException(status_code=404, detail="AI system not found.")

    review = GovernanceReview(ai_system_id=system_id, **payload.model_dump())
    db.add(review)
    db.flush()

    record_audit_event(
        db, "governance_review", review.id, "review_recorded",
        actor=payload.reviewer,
        details={"ai_system_id": system_id, "decision": payload.decision},
    )
    db.commit()
    db.refresh(review)
    return review


@app.get(
    "/systems/{system_id}/reviews",
    response_model=list[GovernanceReviewRead],
)
def list_reviews(system_id: int, db: Session = Depends(get_db)):
    if not db.get(AISystem, system_id):
        raise HTTPException(status_code=404, detail="AI system not found.")
    return (
        db.query(GovernanceReview)
        .filter(GovernanceReview.ai_system_id == system_id)
        .order_by(GovernanceReview.created_at.desc())
        .all()
    )


@app.get("/audit-logs", response_model=list[AuditLogRead])
def list_audit_logs(limit: int = 100, db: Session = Depends(get_db)):
    if not 1 <= limit <= 500:
        raise HTTPException(status_code=400, detail="Limit must be between 1 and 500.")
    return (
        db.query(AuditLog)
        .order_by(AuditLog.created_at.desc())
        .limit(limit)
        .all()
    )



@app.post(
    "/systems/{system_id}/monitoring/drift",
    response_model=MonitoringSnapshotRead,
    status_code=201,
)
def create_drift_snapshot(
    system_id: int,
    payload: DriftMonitorCreate,
    db: Session = Depends(get_db),
):
    system = db.get(AISystem, system_id)
    if not system:
        raise HTTPException(status_code=404, detail="AI system not found.")

    try:
        results = monitor_features(
            payload.reference_data,
            payload.current_data,
            bins=payload.bins,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    snapshot = MonitoringSnapshot(
        ai_system_id=system_id,
        overall_status=results["overall_status"],
        results=results,
    )
    db.add(snapshot)
    db.flush()

    record_audit_event(
        db,
        "monitoring_snapshot",
        snapshot.id,
        "drift_monitoring_completed",
        details={
            "ai_system_id": system_id,
            "overall_status": snapshot.overall_status,
            "features_monitored": results["features_monitored"],
        },
    )

    db.commit()
    db.refresh(snapshot)
    return snapshot


@app.get(
    "/systems/{system_id}/monitoring/history",
    response_model=list[MonitoringSnapshotRead],
)
def list_monitoring_history(
    system_id: int,
    db: Session = Depends(get_db),
):
    if not db.get(AISystem, system_id):
        raise HTTPException(status_code=404, detail="AI system not found.")

    return (
        db.query(MonitoringSnapshot)
        .filter(MonitoringSnapshot.ai_system_id == system_id)
        .order_by(MonitoringSnapshot.created_at.desc())
        .all()
    )
