"""
Email Service - Handles email automation, drafting, and sending
Integrates with SMTP and AI for professional email generation
"""
import uuid
import smtplib
from typing import Dict, List, Optional
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

from backend.config import settings
from backend.database.db import get_db
from backend.ai.response_engine import get_ai_engine

class EmailService:
    def __init__(self):
        self.db = get_db()
        self.ai_engine = get_ai_engine()
        self.smtp_server = settings.SMTP_SERVER
        self.smtp_port = settings.SMTP_PORT
        self.smtp_username = settings.SMTP_USERNAME
        self.smtp_password = settings.SMTP_PASSWORD
        self.from_email = settings.SMTP_FROM_EMAIL
        self.from_name = settings.SMTP_FROM_NAME
    
    def create_draft(self, tenant_id: str, from_user_id: str, recipient: str,
                    purpose: str, key_points: List[str] = None, 
                    email_type: str = "general") -> Dict:
        """
        Create an email draft using AI
        Returns: {email_id, subject, body, preview}
        """
        try:
            if key_points is None:
                key_points = []
            
            # Get sender info
            sender = self.db.get_user(from_user_id)
            sender_name = sender.get("name") if sender else "Corporate Agent"
            sender_role = sender.get("role") if sender else "Support"
            
            # Get recipient info
            recipient_name = recipient.split('@')[0].title()
            
            # Generate subject
            subject = self.ai_engine.generate_email_subject(
                email_type=email_type,
                topic=purpose,
                recipient=recipient_name
            )
            
            # Generate body
            body = self.ai_engine.generate_email_body(
                from_name=sender_name,
                from_role=sender_role,
                recipient_name=recipient_name,
                email_type=email_type,
                purpose=purpose,
                key_points=key_points
            )
            
            # Add signature
            full_body = f"{body}\n\n---\n{sender_name}\n{sender_role}\n{self.from_email}"
            
            # Create draft in database
            email_id = str(uuid.uuid4())
            email = self.db.create_email(
                id=email_id,
                tenant_id=tenant_id,
                from_user_id=from_user_id,
                recipient=recipient,
                subject=subject,
                body=full_body,
                email_type="draft",
                ai_generated=True
            )
            
            return {
                "email_id": email_id,
                "subject": subject,
                "body": full_body,
                "recipient": recipient,
                "status": "draft",
                "ai_generated": True,
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            print(f"[ERROR] Error creating email draft: {e}")
            return {
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    def send_email(self, email_id: str, recipient: str = None, subject: str = None,
                  body: str = None) -> Dict:
        """
        Send an email via SMTP
        Can send existing draft or new email with provided data
        """
        try:
            # If email_id provided, get from database
            if email_id and not (recipient and subject and body):
                email = self.db.get_email(email_id)
                if not email:
                    return {"error": "Email not found", "status": "failed"}
                recipient = email.get("recipient")
                subject = email.get("subject")
                body = email.get("body")
            
            # Validate inputs
            if not (recipient and subject and body):
                return {"error": "Missing required fields", "status": "failed"}
            
            # Check if SMTP is configured
            if not self.smtp_username or not self.smtp_password:
                print("[WARN] SMTP not configured, using mock email send")
                return self._mock_send_email(email_id, recipient, subject)
            
            # Create email message
            msg = MIMEMultipart()
            msg['From'] = f"{self.from_name} <{self.from_email}>"
            msg['To'] = recipient
            msg['Subject'] = subject
            msg.attach(MIMEText(body, 'plain'))
            
            # Send email
            with smtplib.SMTP(self.smtp_server, self.smtp_port, timeout=10) as server:
                server.starttls()
                server.login(self.smtp_username, self.smtp_password)
                server.send_message(msg)
            
            # Update email status
            if email_id:
                self.db.update_email_status(
                    email_id=email_id,
                    status="sent",
                    sent_at=datetime.now().isoformat()
                )
            
            return {
                "email_id": email_id,
                "status": "sent",
                "recipient": recipient,
                "sent_at": datetime.now().isoformat()
            }
        except Exception as e:
            print(f"[ERROR] Error sending email: {e}")
            if email_id:
                self.db.update_email_status(
                    email_id=email_id,
                    status="failed",
                    error=str(e)
                )
            return {
                "error": str(e),
                "status": "failed",
                "email_id": email_id
            }
    
    def get_draft(self, email_id: str) -> Optional[Dict]:
        """Get email draft"""
        try:
            return self.db.get_email(email_id)
        except Exception as e:
            print(f"[ERROR] Error fetching email draft: {e}")
            return None
    
    def get_drafts(self, tenant_id: str) -> List[Dict]:
        """Get all email drafts for a tenant"""
        try:
            return self.db.get_emails_by_tenant(tenant_id, status="draft")
        except Exception as e:
            print(f"[ERROR] Error fetching email drafts: {e}")
            return []
    
    def get_sent_emails(self, tenant_id: str) -> List[Dict]:
        """Get all sent emails for a tenant"""
        try:
            return self.db.get_emails_by_tenant(tenant_id, status="sent")
        except Exception as e:
            print(f"[ERROR] Error fetching sent emails: {e}")
            return []
    
    def update_draft(self, email_id: str, subject: str = None, body: str = None) -> Dict:
        """Update an email draft"""
        try:
            query = "UPDATE emails SET subject = ?, body = ?, updated_at = ? WHERE id = ?"
            self.db.execute(query, (subject, body, datetime.now().isoformat(), email_id))
            return {
                "email_id": email_id,
                "status": "updated",
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            print(f"[ERROR] Error updating email draft: {e}")
            return {"error": str(e)}
    
    def delete_draft(self, email_id: str) -> Dict:
        """Delete an email draft"""
        try:
            query = "DELETE FROM emails WHERE id = ? AND status = 'draft'"
            self.db.execute(query, (email_id,))
            return {
                "email_id": email_id,
                "status": "deleted",
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            print(f"[ERROR] Error deleting email draft: {e}")
            return {"error": str(e)}
    
    def _mock_send_email(self, email_id: str, recipient: str, subject: str) -> Dict:
        """Mock email send for development"""
        print(f"[EMAIL] Mock email sent to {recipient}: {subject}")
        
        if email_id:
            self.db.update_email_status(
                email_id=email_id,
                status="sent",
                sent_at=datetime.now().isoformat()
            )
        
        return {
            "email_id": email_id,
            "status": "sent",
            "recipient": recipient,
            "sent_at": datetime.now().isoformat(),
            "mock": True
        }

# Service instance
email_service = None

def get_email_service() -> EmailService:
    """Get or create email service instance"""
    global email_service
    if email_service is None:
        email_service = EmailService()
    return email_service

