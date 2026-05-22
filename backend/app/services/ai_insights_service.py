# services/ai_insights_service.py — Phase 6
# AI-based task insights: high-priority detection, delay risk, smart assignment

import logging
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app import models

logger = logging.getLogger(__name__)


def get_task_insights(db: Session, current_user: models.User) -> list[dict]:
    """
    Phase 6: Identify high-priority pending tasks and detect delay risks.
    Returns list of AITaskInsight dicts.
    """
    if current_user.role == "admin":
        tasks = db.query(models.Task).filter(models.Task.status != "done").all()
    elif current_user.role == "manager":
        tasks = db.query(models.Task).filter(
            models.Task.created_by_id == current_user.id,
            models.Task.status != "done").all()
    else:
        tasks = db.query(models.Task).filter(
            models.Task.assigned_to_id == current_user.id,
            models.Task.status != "done").all()

    now     = datetime.utcnow()
    results = []

    for task in tasks:
        risk_level  = "low"
        risk_reason = ""
        suggestion  = ""

        # Rule 1: High priority + not started = high risk
        if task.priority == "high" and task.status == "todo":
            risk_level  = "high"
            risk_reason = "High priority task hasn't been started yet"
            suggestion  = "Start this task immediately — it has high priority"

        # Rule 2: Overdue (past due date and not done)
        elif task.due_date and task.due_date < now:
            days_overdue = (now - task.due_date).days
            risk_level   = "high"
            risk_reason  = f"Task is {days_overdue} day(s) overdue"
            suggestion   = "Escalate or reassign — this task is past its deadline"

        # Rule 3: Due within 2 days
        elif task.due_date and task.due_date < now + timedelta(days=2):
            risk_level  = "medium"
            risk_reason = "Task is due within 48 hours"
            suggestion  = "Prioritise this task to meet the deadline"

        # Rule 4: Stuck in in_progress too long (>7 days without update)
        elif task.status == "in_progress":
            days_in_progress = (now - task.updated_at).days if task.updated_at else 0
            if days_in_progress > 7:
                risk_level  = "medium"
                risk_reason = f"Task has been in progress for {days_in_progress} days without update"
                suggestion  = "Check progress — this task may be blocked"

        # Rule 5: Low priority, not started, no due date = low urgency
        elif task.priority == "low" and task.status == "todo" and not task.due_date:
            risk_level  = "low"
            risk_reason = "Low priority task with no deadline"
            suggestion  = "Schedule when capacity allows"

        results.append({
            "task_id":     task.id,
            "task_title":  task.title,
            "risk_level":  risk_level,
            "risk_reason": risk_reason,
            "suggestion":  suggestion,
        })

    # Sort: high risk first
    order = {"high": 0, "medium": 1, "low": 2}
    results.sort(key=lambda x: order.get(x["risk_level"], 3))
    logger.info(f"AI task insights generated for {current_user.email}: {len(results)} tasks analysed")
    return results


def get_smart_assignment_suggestions(db: Session, task_id: int,
                                      current_user: models.User) -> list[dict]:
    """
    Phase 6: Smart task assignment based on workload + historical performance.
    Returns ranked list of users best suited to take the task.
    """
    # Get all employees
    employees = db.query(models.User).filter(
        models.User.role == "employee", models.User.is_active == True
    ).all()

    suggestions = []
    for emp in employees:
        # Count active tasks
        active_tasks = db.query(models.Task).filter(
            models.Task.assigned_to_id == emp.id,
            models.Task.status != "done"
        ).count()

        # Count completed tasks (performance indicator)
        completed_tasks = db.query(models.Task).filter(
            models.Task.assigned_to_id == emp.id,
            models.Task.status == "done"
        ).count()

        # Score: lower active tasks + higher completion = better score
        # Score formula: completed_tasks / (active_tasks + 1) → higher is better
        score = round(completed_tasks / (active_tasks + 1), 2)

        if active_tasks == 0:
            reason = "No active tasks — fully available"
        elif active_tasks <= 2:
            reason = f"Light workload ({active_tasks} active tasks)"
        elif active_tasks <= 5:
            reason = f"Moderate workload ({active_tasks} active tasks)"
        else:
            reason = f"Heavy workload ({active_tasks} active tasks) — consider others"

        suggestions.append({
            "user_id":      emp.id,
            "user_name":    emp.name,
            "active_tasks": active_tasks,
            "score":        score,
            "reason":       reason,
        })

    # Sort: highest score first (best candidate first)
    suggestions.sort(key=lambda x: x["score"], reverse=True)
    logger.info(f"Smart assignment suggestions generated for task {task_id}")
    return suggestions
