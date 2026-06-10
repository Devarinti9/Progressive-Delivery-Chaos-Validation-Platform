from __future__ import annotations
import json
from sqlalchemy.orm import Session
from app.models import AuditEvent

def record_event(db: Session, *, event_type: str, actor: str, resource_type: str, resource_id: str | int, details: dict | None = None) -> AuditEvent:
    event = AuditEvent(event_type=event_type, actor=actor, resource_type=resource_type, resource_id=str(resource_id), details=json.dumps(details or {}, sort_keys=True))
    db.add(event)
    db.commit()
    db.refresh(event)
    return event
