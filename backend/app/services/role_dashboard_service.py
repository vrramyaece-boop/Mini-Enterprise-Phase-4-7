# services/role_dashboard_service.py — Phase 5: Role-based dashboards
import logging
from datetime import datetime
from sqlalchemy.orm import Session, joinedload
from app import models

logger = logging.getLogger(__name__)


def get_employee_dashboard(db: Session, current_user: models.User) -> dict:
    tasks = db.query(models.Task).filter(
        models.Task.assigned_to_id == current_user.id
    ).options(joinedload(models.Task.assignee)).all()

    total = len(tasks); done = sum(1 for t in tasks if t.status == "done")
    return {
        "assigned_tasks":   tasks,
        "pending_requests": db.query(models.Approval).filter(
            models.Approval.requested_by_id == current_user.id,
            models.Approval.status == "pending").count(),
        "my_comments":      db.query(models.Comment).filter(
            models.Comment.user_id == current_user.id).count(),
        "my_notifications": db.query(models.Notification).filter(
            models.Notification.user_id == current_user.id,
            models.Notification.is_read == False).count(),
        "completion_rate":  round((done / total) * 100, 1) if total else 0.0,
        "task_breakdown": {
            "todo":        sum(1 for t in tasks if t.status == "todo"),
            "in_progress": sum(1 for t in tasks if t.status == "in_progress"),
            "review":      sum(1 for t in tasks if t.status == "review"),
            "done":        done,
        },
    }


def get_manager_dashboard(db: Session, current_user: models.User) -> dict:
    from app.services.activity_service import get_recent_activity
    team_tasks = db.query(models.Task).filter(
        models.Task.created_by_id == current_user.id
    ).options(joinedload(models.Task.assignee)).all()
    now         = datetime.utcnow()
    total       = len(team_tasks); done = sum(1 for t in team_tasks if t.status == "done")
    member_ids  = {t.assigned_to_id for t in team_tasks if t.assigned_to_id}
    approval_rows = db.query(models.Approval).filter(
        models.Approval.requested_by_id == current_user.id).all()
    return {
        "team_tasks":        team_tasks,
        "pending_approvals": db.query(models.Approval).filter(
            models.Approval.status == "pending",
            models.Approval.current_level == "manager").count(),
        "team_members":      len(member_ids),
        "overdue_tasks":     sum(1 for t in team_tasks
            if t.due_date and t.due_date < now and t.status != "done"),
        "team_completion":   round((done / total) * 100, 1) if total else 0.0,
        "approval_summary": {
            "pending":  sum(1 for a in approval_rows if a.status == "pending"),
            "approved": sum(1 for a in approval_rows if a.status == "approved"),
            "rejected": sum(1 for a in approval_rows if a.status == "rejected"),
        },
        "recent_activity": get_recent_activity(db, limit=10),
    }


def get_admin_dashboard(db: Session, current_user: models.User) -> dict:
    from app.websocket.connection_manager import manager as ws_manager
    from app.services.cache_service import get_cache_stats
    user_rows = db.query(models.User).all()
    task_rows = db.query(models.Task).all()
    recent_audit = db.query(models.AuditLog).options(
        joinedload(models.AuditLog.actor)
    ).order_by(models.AuditLog.timestamp.desc()).limit(10).all()
    return {
        "total_users":       db.query(models.User).count(),
        "total_tasks":       db.query(models.Task).count(),
        "total_approvals":   db.query(models.Approval).count(),
        "total_documents":   db.query(models.Document).count(),
        "system_health": {
            "db_status":           "healthy",
            "cache_stats":          get_cache_stats(),
            "active_ws_sessions":   ws_manager.active_connection_count(),
            "total_audit_logs":     db.query(models.AuditLog).count(),
            "total_activity_logs":  db.query(models.ActivityLog).count(),
        },
        "user_breakdown": {
            "admin":    sum(1 for u in user_rows if u.role == "admin"),
            "manager":  sum(1 for u in user_rows if u.role == "manager"),
            "employee": sum(1 for u in user_rows if u.role == "employee"),
        },
        "task_status_dist": {
            "todo":        sum(1 for t in task_rows if t.status == "todo"),
            "in_progress": sum(1 for t in task_rows if t.status == "in_progress"),
            "review":      sum(1 for t in task_rows if t.status == "review"),
            "done":        sum(1 for t in task_rows if t.status == "done"),
        },
        "recent_audit_logs":  recent_audit,
        "active_ws_sessions": ws_manager.active_connection_count(),
    }
