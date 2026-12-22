from datetime import datetime, timezone

from sqlalchemy import (
    DateTime,
    Float,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base


def utc_now():
    return datetime.now(timezone.utc)


class AISystem(Base):
    __tablename__ = "ai_systems"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(150), unique=True, nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    owner: Mapped[str] = mapped_column(String(120), nullable=False)
    department: Mapped[str] = mapped_column(String(100), default="Unassigned")
    intended_use: Mapped[str] = mapped_column(Text, nullable=False)
    model_type: Mapped[str] = mapped_column(String(100), nullable=False)
    data_sensitivity: Mapped[str] = mapped_column(String(30), default="internal")
    deployment_status: Mapped[str] = mapped_column(String(30), default="development")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)

    risk_assessments: Mapped[list["RiskAssessment"]] = relationship(
        back_populates="ai_system", cascade="all, delete-orphan"
    )
    model_card: Mapped["ModelCard | None"] = relationship(
        back_populates="ai_system", cascade="all, delete-orphan", uselist=False
    )
    reviews: Mapped[list["GovernanceReview"]] = relationship(
        back_populates="ai_system", cascade="all, delete-orphan"
    )


class RiskAssessment(Base):
    __tablename__ = "risk_assessments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    ai_system_id: Mapped[int] = mapped_column(ForeignKey("ai_systems.id"), nullable=False)
    impact_score: Mapped[int] = mapped_column(Integer, nullable=False)
    likelihood_score: Mapped[int] = mapped_column(Integer, nullable=False)
    risk_score: Mapped[int] = mapped_column(Integer, nullable=False)
    risk_level: Mapped[str] = mapped_column(String(20), nullable=False)
    rationale: Mapped[str] = mapped_column(Text, nullable=False)
    framework: Mapped[str] = mapped_column(String(80), default="NIST AI RMF")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)

    ai_system: Mapped["AISystem"] = relationship(back_populates="risk_assessments")


class ModelCard(Base):
    __tablename__ = "model_cards"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    ai_system_id: Mapped[int] = mapped_column(
        ForeignKey("ai_systems.id"), unique=True, nullable=False
    )
    model_name: Mapped[str] = mapped_column(String(150), nullable=False)
    model_version: Mapped[str] = mapped_column(String(50), nullable=False)
    training_data: Mapped[str] = mapped_column(Text, nullable=False)
    evaluation_metrics: Mapped[dict] = mapped_column(JSON, default=dict)
    limitations: Mapped[str] = mapped_column(Text, nullable=False)
    ethical_considerations: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)

    ai_system: Mapped["AISystem"] = relationship(back_populates="model_card")


class GovernanceReview(Base):
    __tablename__ = "governance_reviews"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    ai_system_id: Mapped[int] = mapped_column(ForeignKey("ai_systems.id"), nullable=False)
    reviewer: Mapped[str] = mapped_column(String(120), nullable=False)
    decision: Mapped[str] = mapped_column(String(30), default="pending")
    comments: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)

    ai_system: Mapped["AISystem"] = relationship(back_populates="reviews")


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    entity_type: Mapped[str] = mapped_column(String(80), nullable=False)
    entity_id: Mapped[int] = mapped_column(Integer, nullable=False)
    action: Mapped[str] = mapped_column(String(100), nullable=False)
    actor: Mapped[str] = mapped_column(String(120), nullable=False)
    details: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)



class MonitoringSnapshot(Base):
    __tablename__ = "monitoring_snapshots"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    ai_system_id: Mapped[int] = mapped_column(
        ForeignKey("ai_systems.id"), nullable=False
    )
    overall_status: Mapped[str] = mapped_column(String(20), nullable=False)
    results: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)

    ai_system: Mapped["AISystem"] = relationship()
