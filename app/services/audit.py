from sqlalchemy.orm import Session

from app.models import AuditLog


def record_audit_event(
    db: Session,
    entity_type: str,
    entity_id: int,
    action: str,
    actor: str = "system",
    details: dict | None = None,
) -> None:
    event = AuditLog(
        entity_type=entity_type,
        entity_id=entity_id,
        action=action,
        actor=actor,
        details=details or {},
    )
    db.add(event)
