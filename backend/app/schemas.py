# schemas.py — Phase 1 + Phase 2 (fully corrected)
# FIX 1: Added StatusHistoryOut schema (spec §5.2 "Track status history")
# FIX 2: Added PerformanceInsights schema (spec §5.5 "Performance insights")

from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime


# ── USER ──────────────────────────────────────────────────────────────────────

class UserCreate(BaseModel):
    name:     str
    email:    EmailStr
    password: str
    role:     Optional[str] = "employee"

class UserOut(BaseModel):
    id:         int
    name:       str
    email:      str
    role:       str
    is_active:  bool
    created_at: datetime
    class Config:
        from_attributes = True


# ── AUTH ──────────────────────────────────────────────────────────────────────

class LoginRequest(BaseModel):
    email:    EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type:   str = "bearer"


# ── TASK ──────────────────────────────────────────────────────────────────────

class TaskCreate(BaseModel):
    title:          str
    description:    Optional[str] = None
    status:         Optional[str] = "todo"
    priority:       Optional[str] = "medium"
    due_date:       Optional[datetime] = None
    assigned_to_id: Optional[int] = None

class TaskUpdate(BaseModel):
    title:          Optional[str] = None
    description:    Optional[str] = None
    status:         Optional[str] = None
    priority:       Optional[str] = None
    due_date:       Optional[datetime] = None

class TaskAssign(BaseModel):
    assigned_to_id: int

# FIX: used by PATCH /tasks/{id}/status
class TaskStatusUpdate(BaseModel):
    status: str   # todo / in_progress / review / done

class TaskOut(BaseModel):
    id:             int
    title:          str
    description:    Optional[str]
    status:         str
    priority:       str
    due_date:       Optional[datetime]
    created_by_id:  int
    assigned_to_id: Optional[int]
    updated_by_id:  Optional[int]
    created_at:     datetime
    updated_at:     datetime
    class Config:
        from_attributes = True


# ── STATUS HISTORY (spec §5.2 "Track status history") ────────────────────────
# Every Kanban move is stored: who moved it, from where, to where, when

class StatusHistoryOut(BaseModel):
    id:              int
    task_id:         int
    changed_by:      int
    from_status:     str
    to_status:       str
    changed_at:      datetime
    changed_by_user: Optional[UserOut] = None   # full user info nested
    class Config:
        from_attributes = True


# ── COMMENT ───────────────────────────────────────────────────────────────────

class CommentCreate(BaseModel):
    content:     str
    is_internal: Optional[bool] = False

class CommentOut(BaseModel):
    id:          int
    task_id:     int
    user_id:     int
    content:     str
    is_internal: bool
    created_at:  datetime
    author:      Optional[UserOut] = None   # real author name/role nested
    class Config:
        from_attributes = True


# ── APPROVAL ──────────────────────────────────────────────────────────────────

class ApprovalCreate(BaseModel):
    title:       str
    description: Optional[str] = None

class ApprovalAction(BaseModel):
    action:  str            # approved / rejected / on_hold / escalate
    comment: Optional[str] = None   # mandatory when action = "rejected"

class ApprovalHistoryOut(BaseModel):
    id:           int
    approval_id:  int
    action_by_id: int
    action:       str
    comment:      Optional[str]
    created_at:   datetime
    actor:        Optional[UserOut] = None
    class Config:
        from_attributes = True

class ApprovalOut(BaseModel):
    id:              int
    title:           str
    description:     Optional[str]
    requested_by_id: int
    status:          str
    current_level:   str
    created_at:      datetime
    updated_at:      datetime
    requester:       Optional[UserOut] = None
    history:         List[ApprovalHistoryOut] = []
    class Config:
        from_attributes = True


# ── DASHBOARD ─────────────────────────────────────────────────────────────────

class DashboardSummary(BaseModel):
    total_tasks:       int
    todo:              int
    in_progress:       int
    review:            int
    done:              int
    pending_approvals: int
    completed_tasks:   int

class TaskDistribution(BaseModel):
    status: str
    count:  int

# FIX: Performance insights schema (spec §5.5 "Performance insights")
class PerformanceInsights(BaseModel):
    completion_rate:       float   # % of tasks marked done
    in_review_rate:        float   # % currently in review
    overdue_tasks:         int     # tasks past due_date and not done
    avg_comments_per_task: float   # collaboration activity metric


# ════════════════════════════════════════════════════════════════
# PHASE 3 SCHEMAS
# ════════════════════════════════════════════════════════════════

# ── DOCUMENT ──────────────────────────────────────────────────

class DocumentOut(BaseModel):
    id:          int
    file_name:   str
    file_path:   str
    file_size:   Optional[int]
    mime_type:   Optional[str]
    version:     int
    uploaded_by: int
    task_id:     Optional[int]
    created_at:  datetime
    uploader:    Optional[UserOut] = None
    class Config:
        from_attributes = True


# ── AUDIT LOG ─────────────────────────────────────────────────

class AuditLogOut(BaseModel):
    id:        int
    user_id:   int
    action:    str
    entity:    str
    entity_id: Optional[int]
    detail:    Optional[str]
    timestamp: datetime
    actor:     Optional[UserOut] = None
    class Config:
        from_attributes = True


# ── NOTIFICATION ──────────────────────────────────────────────

class NotificationOut(BaseModel):
    id:         int
    user_id:    int
    message:    str
    is_read:    bool
    created_at: datetime
    class Config:
        from_attributes = True


# ── AI SUMMARY ────────────────────────────────────────────────

class AISummary(BaseModel):
    total_pending:       int
    high_priority_count: int
    delayed_count:       int
    summary_text:        str         # e.g. "3 high priority tasks pending"
    insights:            List[str]   # list of insight strings
    activity_feed:       List[str]   # recent actions as readable strings


# ════════════════════════════════════════════════════════════════
# PHASE 4 SCHEMAS
# ════════════════════════════════════════════════════════════════

class TokenPair(BaseModel):
    access_token:  str
    refresh_token: str
    token_type:    str = "bearer"

class RefreshRequest(BaseModel):
    refresh_token: str

class PasswordResetRequest(BaseModel):
    email: EmailStr

class PasswordResetConfirm(BaseModel):
    token:        str
    new_password: str

class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password:     str

class PaginatedTasks(BaseModel):
    items:       List[TaskOut]
    total:       int
    page:        int
    page_size:   int
    total_pages: int

class PaginatedAuditLogs(BaseModel):
    items:       List[AuditLogOut]
    total:       int
    page:        int
    page_size:   int
    total_pages: int

class PaginatedNotifications(BaseModel):
    items:       List[NotificationOut]
    total:       int
    page:        int
    page_size:   int
    total_pages: int


# ════════════════════════════════════════════════════════════════
# PHASE 5 SCHEMAS
# ════════════════════════════════════════════════════════════════

class ActivityLogOut(BaseModel):
    id:          int
    user_id:     int
    entity_type: str
    entity_id:   int
    entity_name: Optional[str]
    action:      str
    before_val:  Optional[str]
    after_val:   Optional[str]
    description: Optional[str]
    timestamp:   datetime
    actor:       Optional[UserOut] = None
    class Config:
        from_attributes = True

class PaginatedActivityLogs(BaseModel):
    items:       List[ActivityLogOut]
    total:       int
    page:        int
    page_size:   int
    total_pages: int

class EmployeeDashboard(BaseModel):
    assigned_tasks:   List[TaskOut]
    pending_requests: int
    my_comments:      int
    my_notifications: int
    completion_rate:  float
    task_breakdown:   dict

class ManagerDashboard(BaseModel):
    team_tasks:        List[TaskOut]
    pending_approvals: int
    team_members:      int
    overdue_tasks:     int
    team_completion:   float
    approval_summary:  dict
    recent_activity:   List[ActivityLogOut]

class AdminDashboard(BaseModel):
    total_users:        int
    total_tasks:        int
    total_approvals:    int
    total_documents:    int
    system_health:      dict
    user_breakdown:     dict
    task_status_dist:   dict
    recent_audit_logs:  List[AuditLogOut]
    active_ws_sessions: int


# ════════════════════════════════════════════════════════════════
# PHASE 6 SCHEMAS
# ════════════════════════════════════════════════════════════════

class SmartAssignSuggestion(BaseModel):
    user_id:       int
    user_name:     str
    active_tasks:  int
    score:         float
    reason:        str

class AITaskInsight(BaseModel):
    task_id:      int
    task_title:   str
    risk_level:   str         # low / medium / high
    risk_reason:  str
    suggestion:   str


# ════════════════════════════════════════════════════════════════
# PHASE 7 SCHEMAS
# ════════════════════════════════════════════════════════════════

class OrganizationCreate(BaseModel):
    name: str
    slug: str
    plan: Optional[str] = "basic"

class OrganizationOut(BaseModel):
    id:        int
    name:      str
    slug:      str
    plan:      str
    is_active: bool
    created_at: datetime
    class Config:
        from_attributes = True

class SubscriptionOut(BaseModel):
    id:              int
    organization_id: int
    plan:            str
    credits:         int
    status:          str
    started_at:      datetime
    expires_at:      Optional[datetime]
    class Config:
        from_attributes = True

class PaymentInitiate(BaseModel):
    organization_id: int
    plan:            str        # basic / silver / gold
    gateway:         str        # razorpay / stripe

class PaymentVerify(BaseModel):
    gateway_order_id:   str
    gateway_payment_id: Optional[str] = None
    organization_id:    int
    gateway:            Optional[str] = None

class PaymentOut(BaseModel):
    id:                 int
    organization_id:    int
    gateway:            str
    gateway_order_id:   Optional[str]
    gateway_payment_id: Optional[str]
    amount:             int
    currency:           str
    status:             str
    plan:               str
    created_at:         datetime
    class Config:
        from_attributes = True

PLAN_FEATURES = {
    "basic":  {"max_users": 5,   "max_tasks": 50,  "credits": 100,  "price_inr": 0},
    "silver": {"max_users": 20,  "max_tasks": 500, "credits": 500,  "price_inr": 999},
    "gold":   {"max_users": 100, "max_tasks": 5000,"credits": 2000, "price_inr": 2999},
}
