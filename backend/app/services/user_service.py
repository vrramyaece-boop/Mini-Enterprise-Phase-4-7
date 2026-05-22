# services/user_service.py — All user business logic
import logging
from sqlalchemy.orm import Session
from fastapi import HTTPException
from app import models

logger = logging.getLogger(__name__)


def get_all_users(db: Session):
    logger.info("Fetching all users (admin)")
    return db.query(models.User).all()


def get_user_by_id(db: Session, user_id: int, current_user: models.User):
    if current_user.role != "admin" and current_user.id != user_id:
        raise HTTPException(status_code=403, detail="Access denied")
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user
