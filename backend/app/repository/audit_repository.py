# repository/audit_repository.py
# All raw DB queries for AuditLog model.
# Audit logs are IMMUTABLE — no update/delete methods provided.

import logging
from sqlalchemy.orm import Session, joinedload
from app import models

logger = logging.getLogger(__name__)


def create(db: Session, user_id: int, action: str,
           entity: str, entity_id: int | None = None,
           detail: str | None = None) -> models.AuditLog:
    """
    Write one audit row. Called from every service after any meaningful action.
    Examples:
      action="created_task",   entity="task",     entity_id=5
      action="updated_status", entity="task",     entity_id=5,  detail="todo → in_progress"
      action="submitted",      entity="approval", entity_id=3
      action="uploaded_doc",   entity="document", entity_id=7
    """
    row = models.AuditLog(
        user_id=user_id, action=action,
        entity=entity, entity_id=entity_id, detail=detail,
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


def get_all(db: Session, limit: int = 100) -> list[models.AuditLog]:
    """Admin: all logs, most recent first."""
    return db.query(models.AuditLog).options(
        joinedload(models.AuditLog.actor)
    ).order_by(models.AuditLog.timestamp.desc()).limit(limit).all()


def get_by_user(db: Session, user_id: int,
                limit: int = 50) -> list[models.AuditLog]:
    return db.query(models.AuditLog).filter(
        models.AuditLog.user_id == user_id
    ).options(joinedload(models.AuditLog.actor)
    ).order_by(models.AuditLog.timestamp.desc()).limit(limit).all()


def get_by_entity(db: Session, entity: str,
                  entity_id: int) -> list[models.AuditLog]:
    return db.query(models.AuditLog).filter(
        models.AuditLog.entity == entity,
        models.AuditLog.entity_id == entity_id,
    ).options(joinedload(models.AuditLog.actor)
    ).order_by(models.AuditLog.timestamp.desc()).all()


def get_recent(db: Session, limit: int = 20) -> list[models.AuditLog]:
    """Used by activity feed on dashboard."""
    return db.query(models.AuditLog).options(
        joinedload(models.AuditLog.actor)
    ).order_by(models.AuditLog.timestamp.desc()).limit(limit).all()
