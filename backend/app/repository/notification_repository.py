# repository/notification_repository.py
# All raw DB queries for Notification model.

import logging
from sqlalchemy.orm import Session
from app import models

logger = logging.getLogger(__name__)


def create(db: Session, user_id: int, message: str) -> models.Notification:
    """Create one notification for a specific user."""
    notif = models.Notification(user_id=user_id, message=message)
    db.add(notif)
    db.commit()
    db.refresh(notif)
    return notif


def create_bulk(db: Session, user_ids: list[int],
                message: str) -> list[models.Notification]:
    """Create the same notification for multiple users at once."""
    rows = [models.Notification(user_id=uid, message=message)
            for uid in user_ids]
    db.add_all(rows)
    db.commit()
    return rows


def get_for_user(db: Session, user_id: int,
                 unread_only: bool = False) -> list[models.Notification]:
    q = db.query(models.Notification).filter(
        models.Notification.user_id == user_id
    )
    if unread_only:
        q = q.filter(models.Notification.is_read == False)
    return q.order_by(models.Notification.created_at.desc()).all()


def mark_read(db: Session, notif_id: int,
              user_id: int) -> models.Notification | None:
    """Mark one notification as read. User can only mark their own."""
    notif = db.query(models.Notification).filter(
        models.Notification.id == notif_id,
        models.Notification.user_id == user_id,
    ).first()
    if notif:
        notif.is_read = True
        db.commit()
        db.refresh(notif)
    return notif


def mark_all_read(db: Session, user_id: int) -> int:
    """Mark all of a user's notifications as read. Returns count updated."""
    count = db.query(models.Notification).filter(
        models.Notification.user_id == user_id,
        models.Notification.is_read == False,
    ).update({"is_read": True})
    db.commit()
    return count


def count_unread(db: Session, user_id: int) -> int:
    return db.query(models.Notification).filter(
        models.Notification.user_id == user_id,
        models.Notification.is_read == False,
    ).count()
