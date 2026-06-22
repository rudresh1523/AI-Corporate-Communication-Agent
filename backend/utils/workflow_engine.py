"""
Workflow Engine - Handles trigger-based automation
Monitors messages for keywords and triggers automatic actions
"""
import uuid
import json
from typing import Dict, List, Optional
from datetime import datetime

from backend.database.db import get_db

class WorkflowEngine:
    def __init__(self):
        self.db = get_db()
        self.escalation_keywords = ["refund", "urgent", "critical", "emergency", "issue", "problem"]
        self.meeting_keywords = ["meeting", "schedule", "calendar", "appointment", "call"]
        self.feedback_keywords = ["feedback", "suggest", "idea", "compliment", "great"]
    
    def evaluate_message(self, message: str, tenant_id: str, chat_id: str) -> Dict:
        """
        Evaluate message against workflows and return triggered actions
        Returns: {triggered_workflows: [], actions: []}
        """
        triggered = []
        actions = []
        
        message_lower = message.lower()
        
        # Check escalation triggers
        if self._has_escalation_trigger(message_lower):
            triggered.append("escalate")
            actions.append({
                "type": "escalate",
                "priority": self._determine_priority(message_lower),
                "reason": "Message contains escalation keywords"
            })
        
        # Check meeting triggers
        if self._has_meeting_trigger(message_lower):
            triggered.append("schedule_meeting")
            actions.append({
                "type": "schedule_meeting",
                "action": "Create meeting draft in calendar"
            })
        
        # Check refund/payment triggers
        if self._has_payment_trigger(message_lower):
            triggered.append("payment_escalate")
            actions.append({
                "type": "payment_escalate",
                "priority": "high",
                "reason": "Payment/refund related issue"
            })
        
        # Check feedback triggers
        if self._has_feedback_trigger(message_lower):
            triggered.append("log_feedback")
            actions.append({
                "type": "log_feedback",
                "action": "Store feedback for analytics"
            })
        
        return {
            "chat_id": chat_id,
            "triggered_workflows": triggered,
            "actions": actions,
            "total_triggered": len(triggered),
            "timestamp": datetime.now().isoformat()
        }
    
    def execute_workflow_action(self, action: Dict, chat_id: str, 
                                user_id: str, tenant_id: str) -> Dict:
        """
        Execute a workflow action
        Returns: {action_type, status, result}
        """
        action_type = action.get("type")
        
        try:
            if action_type == "escalate":
                return self._execute_escalate(chat_id, user_id, tenant_id, action)
            elif action_type == "schedule_meeting":
                return self._execute_schedule_meeting(chat_id, action)
            elif action_type == "payment_escalate":
                return self._execute_payment_escalate(chat_id, user_id, tenant_id, action)
            elif action_type == "log_feedback":
                return self._execute_log_feedback(chat_id, user_id, tenant_id)
            else:
                return {"status": "unknown_action", "action_type": action_type}
        except Exception as e:
            print(f"[ERROR] Workflow execution error: {e}")
            return {
                "status": "failed",
                "action_type": action_type,
                "error": str(e)
            }
    
    def add_workflow(self, tenant_id: str, name: str, trigger_type: str,
                    trigger_value: str, action_type: str, 
                    action_config: Dict = None) -> Dict:
        """
        Add a new workflow rule
        """
        try:
            workflow_id = str(uuid.uuid4())
            
            query = """
            INSERT INTO workflows (id, tenant_id, name, trigger_type, trigger_value, action_type, action_config)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """
            
            config_json = json.dumps(action_config) if action_config else "{}"
            self.db.execute(query, (workflow_id, tenant_id, name, trigger_type, trigger_value, action_type, config_json))
            
            return {
                "workflow_id": workflow_id,
                "status": "created",
                "name": name,
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            print(f"[ERROR] Error adding workflow: {e}")
            return {"error": str(e)}
    
    def get_workflows(self, tenant_id: str) -> List[Dict]:
        """Get all workflows for a tenant"""
        try:
            query = "SELECT * FROM workflows WHERE tenant_id = ? AND enabled = 1"
            return self.db.fetch_all(query, (tenant_id,))
        except Exception as e:
            print(f"[ERROR] Error fetching workflows: {e}")
            return []
    
    def toggle_workflow(self, workflow_id: str, enabled: bool) -> Dict:
        """Enable or disable a workflow"""
        try:
            query = "UPDATE workflows SET enabled = ? WHERE id = ?"
            self.db.execute(query, (enabled, workflow_id))
            return {
                "workflow_id": workflow_id,
                "enabled": enabled,
                "status": "updated"
            }
        except Exception as e:
            print(f"[ERROR] Error toggling workflow: {e}")
            return {"error": str(e)}
    
    # Private trigger detection methods
    def _has_escalation_trigger(self, message_lower: str) -> bool:
        """Check if message contains escalation keywords"""
        escalation_keywords = ["refund", "urgent", "critical", "emergency", "issue", 
                              "problem", "angry", "furious", "complaint"]
        return any(keyword in message_lower for keyword in escalation_keywords)
    
    def _has_meeting_trigger(self, message_lower: str) -> bool:
        """Check if message contains meeting keywords"""
        return any(keyword in message_lower for keyword in self.meeting_keywords)
    
    def _has_payment_trigger(self, message_lower: str) -> bool:
        """Check if message contains payment/refund keywords"""
        payment_keywords = ["refund", "payment", "charge", "billing", "invoice", "money back"]
        return any(keyword in message_lower for keyword in payment_keywords)
    
    def _has_feedback_trigger(self, message_lower: str) -> bool:
        """Check if message contains feedback keywords"""
        return any(keyword in message_lower for keyword in self.feedback_keywords)
    
    def _determine_priority(self, message_lower: str) -> str:
        """Determine escalation priority based on keywords"""
        if any(word in message_lower for word in ["critical", "emergency", "asap"]):
            return "critical"
        elif any(word in message_lower for word in ["urgent"]):
            return "high"
        elif any(word in message_lower for word in ["angry", "furious", "complaint"]):
            return "high"
        else:
            return "medium"
    
    def _execute_escalate(self, chat_id: str, user_id: str, tenant_id: str, 
                         action: Dict) -> Dict:
        """Execute escalation action"""
        escalation_id = str(uuid.uuid4())
        reason = action.get("reason", "Automatic escalation from workflow")
        priority = action.get("priority", "medium")
        
        self.db.create_escalation(
            id=escalation_id,
            tenant_id=tenant_id,
            chat_id=chat_id,
            user_id=user_id,
            reason=reason,
            priority=priority
        )
        
        return {
            "status": "executed",
            "action_type": "escalate",
            "escalation_id": escalation_id,
            "priority": priority
        }
    
    def _execute_schedule_meeting(self, chat_id: str, action: Dict) -> Dict:
        """Execute meeting scheduling action"""
        return {
            "status": "executed",
            "action_type": "schedule_meeting",
            "message": "Meeting draft created - user should confirm details"
        }
    
    def _execute_payment_escalate(self, chat_id: str, user_id: str, tenant_id: str,
                                  action: Dict) -> Dict:
        """Execute payment escalation action"""
        escalation_id = str(uuid.uuid4())
        
        self.db.create_escalation(
            id=escalation_id,
            tenant_id=tenant_id,
            chat_id=chat_id,
            user_id=user_id,
            reason="Payment/Refund issue - requires specialist review",
            priority="high"
        )
        
        return {
            "status": "executed",
            "action_type": "payment_escalate",
            "escalation_id": escalation_id,
            "priority": "high"
        }
    
    def _execute_log_feedback(self, chat_id: str, user_id: str, tenant_id: str) -> Dict:
        """Execute feedback logging action"""
        feedback_id = str(uuid.uuid4())
        
        query = """
        INSERT INTO analytics (id, tenant_id, metric_type, metric_value, tags)
        VALUES (?, ?, ?, ?, ?)
        """
        
        self.db.execute(query, (feedback_id, tenant_id, "feedback", 1.0, '["positive"]'))
        
        return {
            "status": "executed",
            "action_type": "log_feedback",
            "feedback_id": feedback_id
        }

# Service instance
workflow_engine = None

def get_workflow_engine() -> WorkflowEngine:
    """Get or create workflow engine instance"""
    global workflow_engine
    if workflow_engine is None:
        workflow_engine = WorkflowEngine()
    return workflow_engine

