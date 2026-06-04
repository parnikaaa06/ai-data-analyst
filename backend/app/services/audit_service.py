from sqlalchemy.orm import Session
from ..models import AuditLog


def log_event(db: Session, user: str, action: str, dataset_id: int = None, details: str = None):
    entry = AuditLog(user=user, action=action, dataset_id=dataset_id, details=details)
    db.add(entry)
    db.commit()
    return entry
