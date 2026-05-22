# repository/document_repository.py
# All raw DB queries for Document model.
# Services call these. Routers never touch DB directly.

import logging
from sqlalchemy.orm import Session, joinedload
from app import models

logger = logging.getLogger(__name__)


def get_by_id(db: Session, doc_id: int) -> models.Document | None:
    return db.query(models.Document).filter(
        models.Document.id == doc_id
    ).options(joinedload(models.Document.uploader)).first()


def get_by_task(db: Session, task_id: int) -> list[models.Document]:
    """All documents attached to a task, newest first."""
    return db.query(models.Document).filter(
        models.Document.task_id == task_id
    ).options(joinedload(models.Document.uploader)
    ).order_by(models.Document.created_at.desc()).all()


def get_latest_version(db: Session, file_name: str,
                        task_id: int | None) -> int:
    """Returns the current highest version number for a filename+task combo."""
    q = db.query(models.Document).filter(
        models.Document.file_name == file_name
    )
    if task_id:
        q = q.filter(models.Document.task_id == task_id)
    last = q.order_by(models.Document.version.desc()).first()
    return last.version if last else 0


def create(db: Session, file_name: str, file_path: str,
           file_size: int | None, mime_type: str | None,
           version: int, uploaded_by: int,
           task_id: int | None) -> models.Document:
    doc = models.Document(
        file_name=file_name, file_path=file_path,
        file_size=file_size, mime_type=mime_type,
        version=version, uploaded_by=uploaded_by, task_id=task_id,
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)
    logger.info(f"Document {doc.id} created: {file_name} v{version}")
    return doc


def get_all(db: Session) -> list[models.Document]:
    """Admin: all documents."""
    return db.query(models.Document).options(
        joinedload(models.Document.uploader)
    ).order_by(models.Document.created_at.desc()).all()


def get_by_uploader(db: Session, user_id: int) -> list[models.Document]:
    """Employee/Manager: own uploads."""
    return db.query(models.Document).filter(
        models.Document.uploaded_by == user_id
    ).options(joinedload(models.Document.uploader)
    ).order_by(models.Document.created_at.desc()).all()
