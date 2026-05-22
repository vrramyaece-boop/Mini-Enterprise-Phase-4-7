# services/activity_service.py — Phase 5: Detailed activity tracking
import logging
from sqlalchemy.orm import Session, joinedload
from fastapi import HTTPException
from app.services.pagination_service import paginate
from app import models

logger = logging.getLogger(__name__)


def log_activity(db: Session, user_id: int, entity_type: str, entity_id: int,
                 entity_name: str | None, action: str, before_val: str | None = None,
                 after_val: str | None = None, description: str | None = None) -> models.ActivityLog:
    row = models.ActivityLog(user_id=user_id, entity_type=entity_type, entity_id=entity_id,
        entity_name=entity_name, action=action, before_val=before_val,
        after_val=after_val, description=description)
    db.add(row); db.commit(); db.refresh(row)
    return row


def get_activity_logs_paginated(db: Session, current_user: models.User, page: int, page_size: int,
                                  entity_type: str | None = None) -> dict:
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    q = db.query(models.ActivityLog).options(joinedload(models.ActivityLog.actor))
    if entity_type:
        q = q.filter(models.ActivityLog.entity_type == entity_type)
    q = q.order_by(models.ActivityLog.timestamp.desc())
    return paginate(q, page, page_size)


def get_entity_history(db: Session, entity_type: str, entity_id: int) -> list:
    return db.query(models.ActivityLog).filter(
        models.ActivityLog.entity_type == entity_type,
        models.ActivityLog.entity_id   == entity_id,
    ).options(joinedload(models.ActivityLog.actor)
    ).order_by(models.ActivityLog.timestamp.desc()).all()


def get_recent_activity(db: Session, limit: int = 20) -> list:
    return db.query(models.ActivityLog).options(
        joinedload(models.ActivityLog.actor)
    ).order_by(models.ActivityLog.timestamp.desc()).limit(limit).all()
