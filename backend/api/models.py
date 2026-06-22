"""
Pydantic models for API request/response validation
"""
from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List, Dict, Any
from datetime import datetime

# Chat Models
class SendMessageRequest(BaseModel):
    tenant_id: str = Field(..., description="Tenant ID")
    user_id: str = Field(..., description="User ID")
    message: str = Field(..., min_length=1, max_length=5000, description="User message")

class ChatResponse(BaseModel):
    chat_id: str
    user_message: str
    ai_response: str
    intent: str
    confidence: float
    should_escalate: bool
    escalation_reason: Optional[str]
    priority: str
    timestamp: str

class ChatHistoryResponse(BaseModel):
    chats: List[Dict[str, Any]]
    count: int
    timestamp: str

class SmartRepliesRequest(BaseModel):
    chat_id: str
    message: str

class SmartRepliesResponse(BaseModel):
    chat_id: str
    replies: Dict[str, str]
    timestamp: str

# Email Models
class CreateEmailDraftRequest(BaseModel):
    tenant_id: str
    from_user_id: str
    recipient: EmailStr
    purpose: str
    key_points: Optional[List[str]] = []
    email_type: str = "general"

class SendEmailRequest(BaseModel):
    email_id: Optional[str] = None
    recipient: Optional[EmailStr] = None
    subject: Optional[str] = None
    body: Optional[str] = None

class EmailDraftResponse(BaseModel):
    email_id: str
    subject: str
    body: str
    recipient: str
    status: str
    ai_generated: bool
    timestamp: str

class EmailSentResponse(BaseModel):
    email_id: str
    status: str
    recipient: str
    sent_at: str

# Escalation Models
class EscalationResponse(BaseModel):
    id: str
    chat_id: str
    reason: str
    priority: str
    resolved: bool
    created_at: str

class ResolveEscalationRequest(BaseModel):
    escalation_id: str
    resolved_by: str
    notes: Optional[str] = None

# Dashboard Models
class DashboardStats(BaseModel):
    total_chats: int
    pending_escalations: int
    sent_emails: int
    active_users: int
    timestamp: str

class UserInfo(BaseModel):
    id: str
    email: str
    name: str
    role: str
    department: Optional[str]
    created_at: str
    is_active: bool

# Workflow Models
class WorkflowRule(BaseModel):
    id: str
    name: str
    trigger_type: str
    trigger_value: str
    action_type: str
    enabled: bool
    created_at: str

class CreateWorkflowRequest(BaseModel):
    name: str
    trigger_type: str
    trigger_value: str
    action_type: str
    action_config: Optional[Dict[str, Any]] = None

class WorkflowResponse(BaseModel):
    workflow_id: str
    status: str
    timestamp: str

# Error Response
class ErrorResponse(BaseModel):
    error: str
    status: str = "error"
    timestamp: str = Field(default_factory=lambda: datetime.now().isoformat())

# Health Check
class HealthCheckResponse(BaseModel):
    status: str
    message: str
    timestamp: str
    version: str = "1.0.0"
