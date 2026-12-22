from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class AISystemCreate(BaseModel):
    name: str = Field(min_length=2, max_length=150)
    description: str = ""
    owner: str = Field(min_length=2, max_length=120)
    department: str = ""
    intended_use: str = ""
    model_type: str = "Not specified"
    data_sensitivity: str = "Internal"
    deployment_status: str = "Development"


class AISystemRead(AISystemCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime


class RiskAssessmentCreate(BaseModel):
    impact_score: int = Field(ge=1, le=10)
    likelihood_score: int = Field(ge=1, le=10)
    rationale: str = ""


class RiskAssessmentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    ai_system_id: int
    impact_score: int
    likelihood_score: int
    risk_score: int
    risk_level: str
    rationale: str
    framework: str
    created_at: datetime


class ModelCardCreate(BaseModel):
    model_name: str
    model_version: str = "1.0"
    training_data: str = ""
    evaluation_metrics: dict = Field(default_factory=dict)
    limitations: str = ""
    ethical_considerations: str = ""


class ModelCardRead(ModelCardCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    ai_system_id: int
    created_at: datetime


class GovernanceReviewCreate(BaseModel):
    reviewer: str
    decision: Literal["pending", "approved", "rejected"]
    comments: str = ""


class GovernanceReviewRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    ai_system_id: int
    reviewer: str
    decision: str
    comments: str
    created_at: datetime


class AuditLogRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    entity_type: str
    entity_id: int
    action: str
    actor: str
    details: dict
    created_at: datetime


class DriftMonitorCreate(BaseModel):
    reference_data: dict[str, list[float]]
    current_data: dict[str, list[float]]
    bins: int = Field(default=10, ge=2, le=50)


class MonitoringSnapshotRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    ai_system_id: int
    overall_status: str
    results: dict
    created_at: datetime
