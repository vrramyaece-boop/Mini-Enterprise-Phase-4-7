# models.py — Phase 1 + Phase 2 (fully corrected)
# FIX 1: "from app.database" → "from database" (flat import)
# FIX 2: Added StatusHistory model — spec §5.2 "Track status history"

import logging
from sqlalchemy import Column, Integer, String, Boolean, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from sqlalchemy.sql import func

# FIX: flat import
from app.database import Base

logger = logging.getLogger(__name__)


# ── USER ──────────────────────────────────────────────────────────────────────
class User(Base):
    __tablename__ = "users"

    id              = Column(Integer, primary_key=True, index=True)
    name            = Column(String(100), nullable=False)
    email           = Column(String(100), unique=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role            = Column(String(20), default="employee")   # admin / manager / employee
    is_active       = Column(Boolean, default=True)
    created_at      = Column(DateTime, server_default=func.now())
    updated_at      = Column(DateTime, server_default=func.now(), onupdate=func.now())

    tasks_created    = relationship("Task", foreign_keys="Task.created_by_id",  back_populates="creator")
    tasks_assigned   = relationship("Task", foreign_keys="Task.assigned_to_id", back_populates="assignee")
    tasks_updated    = relationship("Task", foreign_keys="Task.updated_by_id",  back_populates="updater")
    comments         = relationship("Comment",         back_populates="author")
    approvals_made   = relationship("Approval",        foreign_keys="Approval.requested_by_id", back_populates="requester")
    approval_actions = relationship("ApprovalHistory", back_populates="actor")
    # FIX: relationship for StatusHistory
    status_changes   = relationship("StatusHistory",   back_populates="changed_by_user")


# ── TASK ──────────────────────────────────────────────────────────────────────
class Task(Base):
    __tablename__ = "tasks"

    id             = Column(Integer, primary_key=True, index=True)
    title          = Column(String(200), nullable=False)
    description    = Column(Text, nullable=True)
    # Phase 2: full lifecycle: todo → in_progress → review → done
    status         = Column(String(20), default="todo")
    priority       = Column(String(20), default="medium")
    due_date       = Column(DateTime, nullable=True)

    created_by_id  = Column(Integer, ForeignKey("users.id"), nullable=False)
    assigned_to_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    updated_by_id  = Column(Integer, ForeignKey("users.id"), nullable=True)

    created_at     = Column(DateTime, server_default=func.now())
    updated_at     = Column(DateTime, server_default=func.now(), onupdate=func.now())

    creator        = relationship("User", foreign_keys=[created_by_id],  back_populates="tasks_created")
    assignee       = relationship("User", foreign_keys=[assigned_to_id], back_populates="tasks_assigned")
    updater        = relationship("User", foreign_keys=[updated_by_id],  back_populates="tasks_updated")
    comments       = relationship("Comment",       back_populates="task", cascade="all, delete-orphan")
    # FIX: status_history relationship
    status_history = relationship("StatusHistory", back_populates="task", cascade="all, delete-orphan")


# ── COMMENT ───────────────────────────────────────────────────────────────────
class Comment(Base):
    __tablename__ = "comments"

    id          = Column(Integer, primary_key=True, index=True)
    task_id     = Column(Integer, ForeignKey("tasks.id"), nullable=False)
    user_id     = Column(Integer, ForeignKey("users.id"), nullable=False)
    content     = Column(Text, nullable=False)
    is_internal = Column(Boolean, default=False)   # True = only managers/admins see it
    created_at  = Column(DateTime, server_default=func.now())

    task   = relationship("Task", back_populates="comments")
    author = relationship("User", back_populates="comments")


# ── STATUS HISTORY (FIX: spec §5.2 "Track status history") ───────────────────
# Every time a task moves from one Kanban stage to another, a row is written here.
# This gives a full audit trail: who moved it, from where, to where, and when.
class StatusHistory(Base):
    __tablename__ = "status_history"

    id          = Column(Integer, primary_key=True, index=True)
    task_id     = Column(Integer, ForeignKey("tasks.id"), nullable=False)
    changed_by  = Column(Integer, ForeignKey("users.id"), nullable=False)  # user who moved the card
    from_status = Column(String(20), nullable=False)   # previous stage
    to_status   = Column(String(20), nullable=False)   # new stage
    changed_at  = Column(DateTime, server_default=func.now())

    task             = relationship("Task", back_populates="status_history")
    changed_by_user  = relationship("User", back_populates="status_changes")


# ── APPROVAL ──────────────────────────────────────────────────────────────────
class Approval(Base):
    __tablename__ = "approvals"

    id               = Column(Integer, primary_key=True, index=True)
    title            = Column(String(200), nullable=False)
    description      = Column(Text, nullable=True)
    requested_by_id  = Column(Integer, ForeignKey("users.id"), nullable=False)
    status           = Column(String(20), default="pending")    # pending / approved / rejected / on_hold
    current_level    = Column(String(20), default="manager")    # manager / admin
    created_at       = Column(DateTime, server_default=func.now())
    updated_at       = Column(DateTime, server_default=func.now(), onupdate=func.now())

    requester = relationship("User", foreign_keys=[requested_by_id], back_populates="approvals_made")
    history   = relationship("ApprovalHistory", back_populates="approval", cascade="all, delete-orphan")


# ── APPROVAL HISTORY ──────────────────────────────────────────────────────────
class ApprovalHistory(Base):
    __tablename__ = "approval_history"

    id           = Column(Integer, primary_key=True, index=True)
    approval_id  = Column(Integer, ForeignKey("approvals.id"), nullable=False)
    action_by_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    action       = Column(String(30), nullable=False)   # approved / rejected / on_hold / escalated / submitted
    comment      = Column(Text, nullable=True)          # mandatory on rejection
    created_at   = Column(DateTime, server_default=func.now())

    approval = relationship("Approval", back_populates="history")
    actor    = relationship("User",     back_populates="approval_actions")


# ════════════════════════════════════════════════════════════════
# PHASE 3 MODELS
# ════════════════════════════════════════════════════════════════

# ── DOCUMENT MODEL (spec §7.1) ────────────────────────────────
class Document(Base):
    __tablename__ = "documents"

    id           = Column(Integer, primary_key=True, index=True)
    file_name    = Column(String(255), nullable=False)
    file_path    = Column(String(500), nullable=False)   # path on disk
    file_size    = Column(Integer, nullable=True)         # bytes
    mime_type    = Column(String(100), nullable=True)
    version      = Column(Integer, default=1)             # auto-incremented
    uploaded_by  = Column(Integer, ForeignKey("users.id"), nullable=False)
    task_id      = Column(Integer, ForeignKey("tasks.id"), nullable=True)
    created_at   = Column(DateTime, server_default=func.now())

    uploader = relationship("User",  foreign_keys=[uploaded_by])
    task     = relationship("Task",  foreign_keys=[task_id])


# ── AUDIT LOG MODEL (spec §7.2) ───────────────────────────────
# Immutable log of every meaningful action in the system
# Example: "User A updated Task #5 → Status DONE"
class AuditLog(Base):
    __tablename__ = "audit_logs"

    id        = Column(Integer, primary_key=True, index=True)
    user_id   = Column(Integer, ForeignKey("users.id"), nullable=False)
    action    = Column(String(100), nullable=False)   # e.g. "created_task"
    entity    = Column(String(50),  nullable=False)   # e.g. "task", "approval"
    entity_id = Column(Integer,     nullable=True)    # e.g. task.id
    detail    = Column(Text,        nullable=True)    # human-readable detail
    timestamp = Column(DateTime, default=datetime.utcnow)

    actor = relationship("User", foreign_keys=[user_id])


# ── NOTIFICATION MODEL (spec §7.3) ────────────────────────────
# Auto-triggered on: task assigned, approval actions, comments
class Notification(Base):
    __tablename__ = "notifications"

    id         = Column(Integer, primary_key=True, index=True)
    user_id    = Column(Integer, ForeignKey("users.id"), nullable=False)
    message    = Column(String(500), nullable=False)
    is_read    = Column(Boolean, default=False)
    created_at = Column(DateTime, server_default=func.now())

    recipient = relationship("User", foreign_keys=[user_id])


# ════════════════════════════════════════════════════════════════
# PHASE 4 MODELS
# ════════════════════════════════════════════════════════════════


class RefreshToken(Base):
    __tablename__ = "refresh_tokens"
    id         = Column(Integer, primary_key=True, index=True)
    user_id    = Column(Integer, ForeignKey("users.id"), nullable=False)
    token      = Column(String(512), unique=True, nullable=False, index=True)
    expires_at = Column(DateTime, nullable=False)
    revoked    = Column(Boolean, default=False)
    created_at = Column(DateTime, server_default=func.now())
    user = relationship("User", foreign_keys=[user_id])


class PasswordResetToken(Base):
    __tablename__ = "password_reset_tokens"
    id         = Column(Integer, primary_key=True, index=True)
    user_id    = Column(Integer, ForeignKey("users.id"), nullable=False)
    token      = Column(String(256), unique=True, nullable=False, index=True)
    expires_at = Column(DateTime, nullable=False)
    used       = Column(Boolean, default=False)
    created_at = Column(DateTime, server_default=func.now())
    user = relationship("User", foreign_keys=[user_id])


# ════════════════════════════════════════════════════════════════
# PHASE 5 MODELS
# ════════════════════════════════════════════════════════════════

class ActivityLog(Base):
    __tablename__ = "activity_logs"
    id          = Column(Integer, primary_key=True, index=True)
    user_id     = Column(Integer, ForeignKey("users.id"), nullable=False)
    entity_type = Column(String(30), nullable=False)
    entity_id   = Column(Integer, nullable=False)
    entity_name = Column(String(200), nullable=True)
    action      = Column(String(50), nullable=False)
    before_val  = Column(String(200), nullable=True)
    after_val   = Column(String(200), nullable=True)
    description = Column(Text, nullable=True)
    timestamp   = Column(DateTime, default=datetime.utcnow, index=True)
    actor = relationship("User", foreign_keys=[user_id])


# ════════════════════════════════════════════════════════════════
# PHASE 6 MODELS
# ════════════════════════════════════════════════════════════════

class TaskAssignmentScore(Base):
    """Tracks per-user workload and performance for smart assignment."""
    __tablename__ = "task_assignment_scores"
    id              = Column(Integer, primary_key=True, index=True)
    user_id         = Column(Integer, ForeignKey("users.id"), nullable=False, unique=True)
    active_tasks    = Column(Integer, default=0)
    completed_tasks = Column(Integer, default=0)
    avg_completion_days = Column(Integer, default=0)
    last_updated    = Column(DateTime, server_default=func.now())
    user = relationship("User", foreign_keys=[user_id])


# ════════════════════════════════════════════════════════════════
# PHASE 7 MODELS
# ════════════════════════════════════════════════════════════════

class Organization(Base):
    """Multi-tenant: each org is a separate tenant."""
    __tablename__ = "organizations"
    id         = Column(Integer, primary_key=True, index=True)
    name       = Column(String(200), nullable=False)
    slug       = Column(String(100), unique=True, nullable=False, index=True)
    plan       = Column(String(20), default="basic")   # basic / silver / gold
    is_active  = Column(Boolean, default=True)
    created_at = Column(DateTime, server_default=func.now())
    users         = relationship("OrganizationUser", back_populates="organization")
    subscriptions = relationship("Subscription", back_populates="organization")


class OrganizationUser(Base):
    """Maps users to organizations (multi-tenant membership)."""
    __tablename__ = "organization_users"
    id              = Column(Integer, primary_key=True, index=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False)
    user_id         = Column(Integer, ForeignKey("users.id"), nullable=False)
    role            = Column(String(20), default="employee")
    joined_at       = Column(DateTime, server_default=func.now())
    organization = relationship("Organization", back_populates="users")
    user         = relationship("User", foreign_keys=[user_id])


class Subscription(Base):
    """Subscription plan per organization."""
    __tablename__ = "subscriptions"
    id              = Column(Integer, primary_key=True, index=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False)
    plan            = Column(String(20), nullable=False)   # basic / silver / gold
    credits         = Column(Integer, default=0)
    billing_cycle   = Column(String(20), default="monthly")
    status          = Column(String(20), default="active")
    started_at      = Column(DateTime, server_default=func.now())
    expires_at      = Column(DateTime, nullable=True)
    organization = relationship("Organization", back_populates="subscriptions")


class Payment(Base):
    """Payment records from Razorpay/Stripe."""
    __tablename__ = "payments"
    id              = Column(Integer, primary_key=True, index=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False)
    gateway         = Column(String(20), nullable=False)   # razorpay / stripe
    gateway_order_id   = Column(String(200), nullable=True)
    gateway_payment_id = Column(String(200), nullable=True)
    amount          = Column(Integer, nullable=False)      # in paise/cents
    currency        = Column(String(10), default="INR")
    status          = Column(String(20), default="pending")
    plan            = Column(String(20), nullable=False)
    created_at      = Column(DateTime, server_default=func.now())
    organization = relationship("Organization", foreign_keys=[organization_id])
