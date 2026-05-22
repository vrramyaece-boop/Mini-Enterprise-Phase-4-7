# services/ai_service.py
# AI-powered insights based on live task/approval data.
# Spec §5.4: pending tasks, high priority, delayed tasks.
# Spec §5.5: AI summary section, activity feed.
# No external AI API required — derives insights from DB data.

import logging
from datetime import datetime
from sqlalchemy.orm import Session

from app.repository import audit_repository
from app import models

logger = logging.getLogger(__name__)


def _get_user_tasks(db: Session, current_user: models.User) -> list:
    """Role-filtered tasks for AI analysis."""
    if current_user.role == "admin":
        return db.query(models.Task).all()
    elif current_user.role == "manager":
        return db.query(models.Task).filter(
            models.Task.created_by_id == current_user.id
        ).all()
    else:
        return db.query(models.Task).filter(
            models.Task.assigned_to_id == current_user.id
        ).all()


def get_ai_summary(db: Session, current_user: models.User) -> dict:
    """
    Generates AI-style insights from live data.
    Returns structured summary with text insights and activity feed.

    Examples of output:
      "3 high priority tasks are still pending"
      "2 tasks are overdue — immediate attention needed"
      "Your team completed 5 tasks this week"
    """
    logger.info(f"AI summary requested by {current_user.email}")

    tasks        = _get_user_tasks(db, current_user)
    now          = datetime.utcnow()
    total        = len(tasks)

    # Core counts
    pending       = [t for t in tasks if t.status != "done"]
    high_priority = [t for t in tasks if t.priority == "high" and t.status != "done"]
    delayed       = [t for t in tasks if t.due_date and t.due_date < now and t.status != "done"]
    in_review     = [t for t in tasks if t.status == "review"]
    completed     = [t for t in tasks if t.status == "done"]
    todo_tasks    = [t for t in tasks if t.status == "todo"]

    # Build insight messages
    insights: list[str] = []

    if not tasks:
        insights.append("No tasks found. Create your first task to get started!")
    else:
        # High priority insight
        if high_priority:
            names = ", ".join(f'"{t.title}"' for t in high_priority[:3])
            suffix = f" including {names}" if len(high_priority) <= 3 else ""
            insights.append(
                f"🔴 {len(high_priority)} high priority task{'s' if len(high_priority) > 1 else ''} "
                f"still pending{suffix}"
            )

        # Delayed/overdue insight
        if delayed:
            insights.append(
                f"⏰ {len(delayed)} task{'s are' if len(delayed) > 1 else ' is'} overdue "
                f"— immediate attention needed"
            )

        # Pending insight
        if pending:
            insights.append(
                f"📋 {len(pending)} task{'s' if len(pending) > 1 else ''} pending "
                f"({len(todo_tasks)} not started, {len(in_review)} in review)"
            )

        # Completion insight
        if completed:
            rate = round((len(completed) / total) * 100)
            insights.append(
                f"✅ {len(completed)} task{'s' if len(completed) > 1 else ''} completed "
                f"({rate}% completion rate)"
            )

        # All-clear insight
        if not high_priority and not delayed and pending:
            insights.append(
                "👍 No high priority or overdue tasks — good progress!"
            )

    # Pending approvals insight
    if current_user.role in ("admin", "manager"):
        pending_approvals = db.query(models.Approval).filter(
            models.Approval.status == "pending"
        ).count()
        if pending_approvals:
            insights.append(
                f"📨 {pending_approvals} approval request{'s' if pending_approvals > 1 else ''} "
                f"awaiting your review"
            )

    # Build summary text
    if not tasks:
        summary_text = "No tasks yet. Start by creating your first task."
    elif not pending:
        summary_text = f"🎉 All {total} tasks are complete!"
    else:
        parts = []
        if high_priority:
            parts.append(f"{len(high_priority)} high priority pending")
        if delayed:
            parts.append(f"{len(delayed)} overdue")
        parts.append(f"{len(completed)}/{total} done")
        summary_text = " · ".join(parts)

    # Activity feed from audit logs
    recent_logs = audit_repository.get_recent(db, limit=10)
    activity_feed = []
    for log in recent_logs:
        actor_name = log.actor.name if log.actor else f"User #{log.user_id}"
        action_str = log.action.replace("_", " ")
        detail_str = f": {log.detail}" if log.detail else ""
        ts         = log.timestamp.strftime("%b %d, %H:%M")
        activity_feed.append(
            f"[{ts}] {actor_name} {action_str} {log.entity} #{log.entity_id}{detail_str}"
        )

    return {
        "total_pending":       len(pending),
        "high_priority_count": len(high_priority),
        "delayed_count":       len(delayed),
        "summary_text":        summary_text,
        "insights":            insights,
        "activity_feed":       activity_feed,
    }
