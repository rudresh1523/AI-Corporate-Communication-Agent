"""
Chat Service - Handles real-time chat logic and message management
Integrates with AI engine for responses and escalation
"""
import uuid
from typing import Dict, List, Optional
from datetime import datetime

from backend.database.db import get_db
from backend.ai.response_engine import get_ai_engine

class ChatService:
    def __init__(self):
        self.db = get_db()
        self.ai_engine = get_ai_engine()
    
    def send_message(self, tenant_id: str, user_id: str, message: str) -> Dict:
        """
        Process incoming message and generate AI response
        Returns: {chat_id, user_message, ai_response, intent, should_escalate}
        """
        chat_id = str(uuid.uuid4())
        
        try:
            # Create chat record
            chat = self.db.create_chat(
                id=chat_id,
                tenant_id=tenant_id,
                user_id=user_id,
                user_message=message
            )
            
            # Generate AI response
            ai_result = self.ai_engine.generate_response(message, tenant_id)
            
            # Update chat with AI response
            self.db.update_chat_response(
                chat_id=chat_id,
                ai_response=ai_result.get("response"),
                intent=ai_result.get("intent"),
                confidence=ai_result.get("confidence")
            )
            
            # Check for escalation
            if ai_result.get("should_escalate"):
                escalation_id = str(uuid.uuid4())
                self.db.create_escalation(
                    id=escalation_id,
                    tenant_id=tenant_id,
                    chat_id=chat_id,
                    user_id=user_id,
                    reason=ai_result.get("escalation_reason"),
                    priority=ai_result.get("priority", "medium")
                )
            
            # Log AI interaction
            self.db.log_ai_interaction(
                chat_id=chat_id,
                tenant_id=tenant_id,
                prompt=message,
                response=ai_result.get("response"),
                model="gpt-3.5-turbo",
                tokens=100,  # Estimate
                processing_time=50
            )
            
            return {
                "chat_id": chat_id,
                "user_message": message,
                "ai_response": ai_result.get("response"),
                "intent": ai_result.get("intent"),
                "confidence": ai_result.get("confidence"),
                "should_escalate": ai_result.get("should_escalate"),
                "escalation_reason": ai_result.get("escalation_reason"),
                "priority": ai_result.get("priority"),
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            print(f"[ERROR] Error in send_message: {e}")
            return {
                "chat_id": chat_id,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    def get_chat_history(self, user_id: str, tenant_id: str, limit: int = 50) -> List[Dict]:
        """Get chat history for a user"""
        try:
            chats = self.db.get_chat_history(user_id, tenant_id, limit)
            return chats
        except Exception as e:
            print(f"[ERROR] Error fetching chat history: {e}")
            return []
    
    def generate_smart_replies(self, chat_id: str, message: str) -> Dict[str, str]:
        """
        Generate 3 smart reply options for a message
        Returns: {formal, short, friendly}
        """
        try:
            replies = self.ai_engine.generate_smart_replies(message)
            
            # Store replies in database
            reply_id = str(uuid.uuid4())
            # TODO: Create suggested_replies table operations in DB
            
            return {
                "chat_id": chat_id,
                "replies": replies,
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            print(f"[ERROR] Error generating smart replies: {e}")
            return {
                "chat_id": chat_id,
                "replies": {
                    "formal": "Thank you for your message.",
                    "short": "Thank you.",
                    "friendly": "Thanks! 😊"
                }
            }
    
    def get_user_chats(self, tenant_id: str, user_id: str = None) -> List[Dict]:
        """
        Get all chats for a user or all chats for a tenant
        """
        try:
            if user_id:
                return self.db.get_chat_history(user_id, tenant_id, limit=100)
            else:
                # Get all chats for tenant
                query = "SELECT * FROM chats WHERE tenant_id = ? ORDER BY timestamp DESC LIMIT 100"
                return self.db.fetch_all(query, (tenant_id,))
        except Exception as e:
            print(f"[ERROR] Error fetching user chats: {e}")
            return []
    
    def mark_as_resolved(self, chat_id: str) -> bool:
        """Mark chat/escalation as resolved"""
        try:
            chat = self.db.get_chat(chat_id)
            if chat and chat.get('is_escalated'):
                # Find and resolve escalation
                query = "UPDATE escalations SET resolved = 1, resolved_at = ? WHERE chat_id = ?"
                self.db.execute(query, (datetime.now().isoformat(), chat_id))
                return True
            return False
        except Exception as e:
            print(f"[ERROR] Error resolving chat: {e}")
            return False

# Service instance
chat_service = None

def get_chat_service() -> ChatService:
    """Get or create chat service instance"""
    global chat_service
    if chat_service is None:
        chat_service = ChatService()
    return chat_service

