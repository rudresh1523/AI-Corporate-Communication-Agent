"""
FastAPI routes for AI Corporate Communication Agent
Handles all API endpoints for chat, email, workflows, and admin
"""
from fastapi import APIRouter, HTTPException, WebSocket, WebSocketDisconnect, Query
from datetime import datetime
import uuid
import json
from typing import Dict

from backend.services.chat_service import get_chat_service
from backend.services.email_service import get_email_service
from backend.utils.workflow_engine import get_workflow_engine
from backend.database.db import get_db
from backend.config import settings

# Create routers
router = APIRouter(prefix="/api", tags=["chat"])
email_router = APIRouter(prefix="/api/email", tags=["email"])
workflow_router = APIRouter(prefix="/api/workflow", tags=["workflow"])
admin_router = APIRouter(prefix="/api/admin", tags=["admin"])

# Initialize services
chat_service = get_chat_service()
email_service = get_email_service()
workflow_engine = get_workflow_engine()
db = get_db()

# ==================== HEALTH CHECK ====================
@router.get("/health")
async def health_check():
    """Check API health status"""
    return {
        "status": "healthy",
        "message": "AI Corporate Communication Agent is running",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0"
    }

# ==================== CHAT ENDPOINTS ====================
@router.post("/chat/send")
async def send_message(request: dict):
    """Send a message and get AI response"""
    try:
        result = chat_service.send_message(
            tenant_id=request.get("tenant_id", "default-tenant"),
            user_id=request.get("user_id"),
            message=request.get("message")
        )
        
        if "error" in result:
            raise HTTPException(status_code=500, detail=result["error"])
        
        # Check workflows
        workflow_result = workflow_engine.evaluate_message(
            request.get("message"), request.get("tenant_id", "default-tenant"), result["chat_id"]
        )
        
        # Execute triggered workflows
        for action in workflow_result.get("actions", []):
            workflow_engine.execute_workflow_action(
                action, result["chat_id"], request.get("user_id"), request.get("tenant_id", "default-tenant")
            )
        
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/chat/history/{user_id}")
async def get_chat_history(user_id: str, tenant_id: str = Query("default-tenant")):
    """Get chat history for a user"""
    try:
        chats = chat_service.get_chat_history(user_id, tenant_id)
        return {
            "chats": chats,
            "count": len(chats),
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/chat/{chat_id}")
async def get_chat(chat_id: str):
    """Get specific chat message"""
    try:
        chat = db.get_chat(chat_id)
        if not chat:
            raise HTTPException(status_code=404, detail="Chat not found")
        return chat
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/chat/suggest-replies")
async def suggest_replies(request: dict):
    """Get 3 smart reply options"""
    try:
        result = chat_service.generate_smart_replies(
            request.get("chat_id"), request.get("message")
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ==================== EMAIL ENDPOINTS ====================
@email_router.post("/draft")
async def create_email_draft(request: dict):
    """Create an AI-generated email draft"""
    try:
        result = email_service.create_draft(
            tenant_id=request.get("tenant_id", "default-tenant"),
            from_user_id=request.get("from_user_id"),
            recipient=request.get("recipient"),
            purpose=request.get("purpose"),
            key_points=request.get("key_points", []),
            email_type=request.get("email_type", "general")
        )
        
        if "error" in result:
            raise HTTPException(status_code=500, detail=result["error"])
        
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@email_router.post("/send")
async def send_email(request: dict):
    """Send an email"""
    try:
        result = email_service.send_email(
            email_id=request.get("email_id"),
            recipient=request.get("recipient"),
            subject=request.get("subject"),
            body=request.get("body")
        )
        
        if "error" in result:
            raise HTTPException(status_code=500, detail=result["error"])
        
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@email_router.get("/draft/{email_id}")
async def get_email_draft(email_id: str):
    """Get an email draft"""
    try:
        email = email_service.get_draft(email_id)
        if not email:
            raise HTTPException(status_code=404, detail="Email not found")
        return email
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@email_router.get("/drafts")
async def get_drafts(tenant_id: str = Query("default-tenant")):
    """Get all email drafts for a tenant"""
    try:
        drafts = email_service.get_drafts(tenant_id)
        return {
            "drafts": drafts,
            "count": len(drafts),
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@email_router.patch("/draft/{email_id}")
async def update_email_draft(email_id: str, subject: str = None, body: str = None):
    """Update an email draft"""
    try:
        result = email_service.update_draft(email_id, subject, body)
        if "error" in result:
            raise HTTPException(status_code=500, detail=result["error"])
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ==================== WORKFLOW ENDPOINTS ====================
@workflow_router.get("/workflows")
async def get_workflows(tenant_id: str = Query("default-tenant")):
    """Get all workflows for a tenant"""
    try:
        workflows = workflow_engine.get_workflows(tenant_id)
        return {
            "workflows": workflows,
            "count": len(workflows),
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@workflow_router.post("/workflows")
async def create_workflow(request: dict):
    """Create a new workflow"""
    try:
        result = workflow_engine.add_workflow(
            tenant_id=request.get("tenant_id", "default-tenant"),
            name=request.get("name"),
            trigger_type=request.get("trigger_type"),
            trigger_value=request.get("trigger_value"),
            action_type=request.get("action_type"),
            action_config=request.get("action_config")
        )
        
        if "error" in result:
            raise HTTPException(status_code=500, detail=result["error"])
        
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@workflow_router.patch("/workflows/{workflow_id}")
async def update_workflow(workflow_id: str, enabled: bool = True):
    """Enable or disable a workflow"""
    try:
        result = workflow_engine.toggle_workflow(workflow_id, enabled)
        if "error" in result:
            raise HTTPException(status_code=500, detail=result["error"])
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ==================== ADMIN ENDPOINTS ====================
@admin_router.get("/dashboard")
async def get_dashboard(tenant_id: str = Query("default-tenant")):
    """Get admin dashboard statistics"""
    try:
        stats = db.get_dashboard_stats(tenant_id)
        return stats
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@admin_router.get("/escalations")
async def get_escalations(tenant_id: str = Query("default-tenant"), resolved: bool = Query(False)):
    """Get escalated messages"""
    try:
        escalations = db.get_escalations(tenant_id, resolved)
        return {
            "escalations": escalations,
            "count": len(escalations),
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@admin_router.post("/escalations/{escalation_id}/resolve")
async def resolve_escalation(escalation_id: str, request: dict):
    """Resolve an escalation"""
    try:
        db.resolve_escalation(
            escalation_id=escalation_id,
            resolved_by=request.get("resolved_by"),
            notes=request.get("notes")
        )
        return {
            "escalation_id": escalation_id,
            "status": "resolved",
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@admin_router.get("/emails")
async def get_emails(tenant_id: str = Query("default-tenant"), status: str = Query(None)):
    """Get emails for a tenant"""
    try:
        emails = email_service.get_drafts(tenant_id) if status == "draft" else email_service.get_sent_emails(tenant_id)
        return {
            "emails": emails,
            "count": len(emails),
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@admin_router.get("/employees")
async def get_all_employees():
    """Get all employees in company"""
    try:
        from backend.services.company_service import get_company_service
        company_service = get_company_service()
        employees = company_service.get_all_employees()
        return {
            "employees": employees,
            "count": len(employees),
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@admin_router.get("/departments")
async def get_all_departments():
    """Get all departments in company"""
    try:
        from backend.services.company_service import get_company_service
        company_service = get_company_service()
        departments = company_service.get_all_departments()
        return {
            "departments": departments,
            "count": len(departments),
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@admin_router.post("/send-internal-email")
async def send_internal_email(request: dict):
    """Send email from one employee to another or to department
    
    Payload:
    {
        "from_employee_id": "emp-001",
        "to_employee_ids": ["emp-002", "emp-003"],  // OR
        "to_department": "SUPPORT",                  // OR
        "subject": "Urgent Meeting Request",
        "message": "Please join meeting at 3 PM",
        "email_type": "meeting|update|announcement|urgent",
        "is_manager": true,
        "manager_id": "emp-001"
    }
    """
    try:
        from backend.services.company_service import get_company_service
        from backend.ai.response_engine import get_ai_engine
        
        company_service = get_company_service()
        ai_engine = get_ai_engine()
        
        from_emp_id = request.get("from_employee_id")
        to_emp_ids = request.get("to_employee_ids", [])
        to_dept = request.get("to_department")
        subject = request.get("subject", "Corporate Communication")
        message = request.get("message", "")
        email_type = request.get("email_type", "update")
        is_manager = request.get("is_manager", False)
        
        # Get sender details
        sender = company_service.get_employee_by_id(from_emp_id)
        if not sender:
            raise HTTPException(status_code=404, detail="Sender employee not found")
        
        # Get recipient list
        recipients = []
        if to_emp_ids:
            for emp_id in to_emp_ids:
                emp = company_service.get_employee_by_id(emp_id)
                if emp:
                    recipients.append(emp)
        elif to_dept:
            recipients = company_service.get_employees_by_department(to_dept)
        
        if not recipients:
            raise HTTPException(status_code=400, detail="No valid recipients found")
        
        # Generate professional email
        email_body = ai_engine.generate_email_body(
            message_type=email_type,
            subject=subject,
            body=message,
            sender_name=sender.get("name"),
            sender_title=sender.get("title")
        )
        
        # Record email in database
        email_id = str(uuid.uuid4())
        sent_emails = []
        
        for recipient in recipients:
            email_record = {
                "email_id": email_id,
                "from_employee_id": from_emp_id,
                "from_name": sender.get("name"),
                "from_email": sender.get("email"),
                "to_employee_id": recipient.get("id"),
                "to_name": recipient.get("name"),
                "to_email": recipient.get("email"),
                "subject": subject,
                "body": email_body,
                "email_type": email_type,
                "status": "sent",
                "timestamp": datetime.now().isoformat(),
                "is_manager_email": is_manager
            }
            
            # Save to database
            db.execute(
                """INSERT INTO emails 
                   (email_id, from_employee_id, from_name, from_email, to_employee_id, 
                    to_name, to_email, subject, body, email_type, status, timestamp, is_manager_email)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    email_record["email_id"],
                    email_record["from_employee_id"],
                    email_record["from_name"],
                    email_record["from_email"],
                    email_record["to_employee_id"],
                    email_record["to_name"],
                    email_record["to_email"],
                    email_record["subject"],
                    email_record["body"],
                    email_record["email_type"],
                    email_record["status"],
                    email_record["timestamp"],
                    email_record["is_manager_email"]
                )
            )
            
            sent_emails.append(email_record)
        
        return {
            "status": "success",
            "email_id": email_id,
            "sent_count": len(sent_emails),
            "recipients": [r.get("name") for r in recipients],
            "subject": subject,
            "timestamp": datetime.now().isoformat()
        }
    except HTTPException as he:
        raise he
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@admin_router.get("/internal-emails/{from_employee_id}")
async def get_employee_emails(from_employee_id: str):
    """Get all emails sent by an employee"""
    try:
        # Query from database
        emails = db.execute(
            "SELECT * FROM emails WHERE from_employee_id = ? ORDER BY timestamp DESC",
            (from_employee_id,)
        ).fetchall()
        
        return {
            "emails": emails,
            "count": len(emails),
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@admin_router.get("/team-info/{employee_id}")
async def get_team_info(employee_id: str):
    """Get team information for an employee (if manager)"""
    try:
        from backend.services.company_service import get_company_service
        company_service = get_company_service()
        
        employee = company_service.get_employee_by_id(employee_id)
        if not employee:
            raise HTTPException(status_code=404, detail="Employee not found")
        
        team = []
        if employee.get("is_manager") and employee.get("team"):
            for team_member_id in employee.get("team", []):
                team_member = company_service.get_employee_by_id(team_member_id)
                if team_member:
                    team.append(team_member)
        
        return {
            "employee": employee,
            "is_manager": employee.get("is_manager", False),
            "team": team,
            "team_size": len(team),
            "timestamp": datetime.now().isoformat()
        }
    except HTTPException as he:
        raise he
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@admin_router.get("/users")
async def get_users(tenant_id: str = Query("default-tenant")):
    """Get all users for a tenant"""
    try:
        users = db.get_users_by_tenant(tenant_id)
        return {
            "users": users,
            "count": len(users),
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ==================== WEBSOCKET ENDPOINTS ====================
class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
    
    async def connect(self, user_id: str, websocket: WebSocket):
        await websocket.accept()
        self.active_connections[user_id] = websocket
    
    async def disconnect(self, user_id: str):
        del self.active_connections[user_id]
    
    async def broadcast(self, message: dict):
        for connection in self.active_connections.values():
            try:
                await connection.send_json(message)
            except:
                pass

manager = ConnectionManager()

@router.websocket("/ws/chat/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: str, tenant_id: str = Query("default-tenant")):
    """WebSocket endpoint for real-time chat"""
    await manager.connect(user_id, websocket)
    try:
        while True:
            data = await websocket.receive_text()
            message_data = json.loads(data)
            
            # Process message
            result = chat_service.send_message(
                tenant_id=tenant_id,
                user_id=user_id,
                message=message_data.get("message", "")
            )
            
            # Send response back
            await websocket.send_json({
                "type": "response",
                "data": result
            })
    except WebSocketDisconnect:
        manager.disconnect(user_id)

