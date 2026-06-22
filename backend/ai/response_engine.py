"""
AI Response Engine using OpenAI API
Handles intent detection, response generation, and escalation decisions
Enhanced with company data and professional formatting
"""
import json
import time
import re
from typing import Dict, Optional, List, Tuple
from datetime import datetime
import uuid

try:
    import openai
except ImportError:
    openai = None

from backend.config import settings
from backend.ai.prompt_templates import (
    SYSTEM_PROMPT, CHAT_RESPONSE_TEMPLATE, INTENT_DETECTION_PROMPT,
    SMART_REPLY_FORMAL, SMART_REPLY_SHORT, SMART_REPLY_FRIENDLY,
    ESCALATION_DECISION_PROMPT, EMAIL_SUBJECT_GENERATOR,
    EMAIL_BODY_GENERATOR, format_prompt
)
from backend.database.db import get_db
from backend.services.company_service import get_company_service
from backend.ai.intent_parser import get_intent_parser

class AIResponseEngine:
    def __init__(self):
        self.client = None
        self.model = settings.OPENAI_MODEL
        self.temperature = settings.OPENAI_TEMPERATURE
        self.max_tokens = 500
        self.company_service = get_company_service()
        self.intent_parser = get_intent_parser()
        
        if settings.OPENAI_API_KEY:
            openai.api_key = settings.OPENAI_API_KEY
            self.client = openai.OpenAI(api_key=settings.OPENAI_API_KEY)
        else:
            print("[WARN] OpenAI API key not configured")
    
    def generate_response(self, message: str, tenant_id: str = "default-tenant", 
                         user_context: Dict = None) -> Dict:
        """
        Generate AI response for a user message with company context
        Returns: {response, intent, confidence, should_escalate}
        """
        try:
            # Parse intent using improved parser
            intent_result = self.intent_parser.parse(message)
            
            # Handle special intents with company data
            if intent_result["intent"] == "greeting":
                return self._handle_greeting(message, intent_result)
            elif intent_result["intent"] == "hr_query":
                return self._handle_hr_query(message, intent_result)
            elif intent_result["intent"] == "billing_issue":
                return self._handle_billing_query(message, intent_result)
            elif intent_result["intent"] == "support_issue":
                return self._handle_support_query(message, intent_result)
            
            # Generate standard response with company context
            if not self.client:
                return self._mock_response_with_context(message, intent_result)
            
            company_context = self.company_service.get_company_context()
            prompt = format_prompt(
                CHAT_RESPONSE_TEMPLATE,
                message=message
            )
            
            system_prompt = f"{SYSTEM_PROMPT}\n\nCompany Context:\n{company_context}"
            response_text = self._call_openai(system_prompt, prompt)
            
            return {
                "response": response_text,
                "intent": intent_result.get("intent", "unknown"),
                "confidence": intent_result.get("confidence", 0.5),
                "should_escalate": intent_result.get("requires_escalation", False),
                "escalation_reason": None,
                "priority": self.intent_parser.get_escalation_priority(message),
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            print(f"[ERROR] Error generating response: {e}")
            return {
                "response": "Thank you for your message. Our team will assist you shortly.",
                "intent": "error",
                "confidence": 0.0,
                "should_escalate": True,
                "escalation_reason": "AI engine error",
                "priority": "medium",
                "error": str(e)
            }
    
    def detect_intent(self, message: str) -> Dict:
        """
        Detect intent of the message using AI
        Returns: {intent, confidence, keywords}
        """
        if not self.client:
            return self._mock_intent_detection(message)
        
        try:
            response_text = self._call_openai(
                "You are an intent detection system.",
                format_prompt(INTENT_DETECTION_PROMPT, message=message)
            )
            
            # Parse JSON response
            intent_data = self._parse_json_response(response_text)
            return intent_data if intent_data else {"intent": "unknown", "confidence": 0.5}
        except Exception as e:
            print(f"[ERROR] Intent detection error: {e}")
            return {"intent": "error", "confidence": 0.0}
    
    def check_escalation(self, message: str) -> Dict:
        """
        Determine if message should be escalated
        Returns: {should_escalate, reason, priority}
        """
        if not self.client:
            return self._mock_escalation_check(message)
        
        try:
            response_text = self._call_openai(
                "You are an escalation decision system.",
                format_prompt(ESCALATION_DECISION_PROMPT, message=message)
            )
            
            escalation_data = self._parse_json_response(response_text)
            return escalation_data if escalation_data else {
                "should_escalate": False,
                "reason": None,
                "priority": "low"
            }
        except Exception as e:
            print(f"[ERROR] Escalation check error: {e}")
            return {"should_escalate": False, "reason": None, "priority": "low"}
    
    def generate_smart_replies(self, message: str) -> Dict[str, str]:
        """
        Generate 3 variant replies (formal, short, friendly)
        """
        if not self.client:
            return self._mock_smart_replies(message)
        
        try:
            formal = self._call_openai(
                SYSTEM_PROMPT,
                format_prompt(SMART_REPLY_FORMAL, message=message),
                max_tokens=150
            )
            
            short = self._call_openai(
                SYSTEM_PROMPT,
                format_prompt(SMART_REPLY_SHORT, message=message),
                max_tokens=80
            )
            
            friendly = self._call_openai(
                SYSTEM_PROMPT,
                format_prompt(SMART_REPLY_FRIENDLY, message=message),
                max_tokens=150
            )
            
            return {
                "formal": formal,
                "short": short,
                "friendly": friendly
            }
        except Exception as e:
            print(f"[ERROR] Smart reply generation error: {e}")
            return {
                "formal": "Thank you for reaching out. How can I assist you?",
                "short": "Thank you. How can I help?",
                "friendly": "Thanks for getting in touch! 😊 What can I do for you?"
            }
    
    def generate_email_subject(self, email_type: str, topic: str, 
                              recipient: str = "Client") -> str:
        """
        Generate professional email subject line - short and action-oriented
        """
        try:
            subject_templates = {
                "meeting": f"Meeting Request: {topic}",
                "followup": f"Follow-up: {topic}",
                "update": f"Update: {topic}",
                "support": f"Support: {topic}",
                "confirmation": f"Confirmation: {topic}",
                "information": f"Information: {topic}",
                "proposal": f"Proposal: {topic}",
                "feedback": f"Feedback: {topic}"
            }
            
            subject = subject_templates.get(email_type.lower(), f"Re: {topic}")
            
            # Ensure subject is not too long
            if len(subject) > 60:
                subject = subject[:57] + "..."
            
            return subject.strip()
        except Exception as e:
            print(f"[ERROR] Email subject generation error: {e}")
            return f"Re: {topic}"
    
    def generate_email_body(self, from_name: str, from_role: str, recipient_name: str,
                           email_type: str, purpose: str, key_points: List[str]) -> str:
        """
        Generate professional email body - short, concise, no long paragraphs
        """
        try:
            # Build email with structured format
            body = f"""Dear {recipient_name},

{purpose}

"""
            
            if key_points:
                body += "Key Details:\n"
                for point in key_points:
                    body += f"• {point}\n"
                body += "\n"
            
            if email_type == "meeting":
                body += "Please let me know if this works for you or if you'd like to reschedule.\n\n"
            elif email_type == "update":
                body += "Please feel free to reach out if you have any questions.\n\n"
            elif email_type == "support":
                body += "We're here to help. Reply with any additional details you can provide.\n\n"
            elif email_type == "followup":
                body += "Looking forward to your response.\n\n"
            else:
                body += "Thank you for your time.\n\n"
            
            body += f"Best regards,\n{from_name}\n{from_role}"
            
            return body.strip()
        except Exception as e:
            print(f"[ERROR] Email body generation error: {e}")
            return self._mock_email_body(from_name, recipient_name, purpose)
    
    # Private helper methods
    def _handle_greeting(self, message: str, intent_result: Dict) -> Dict:
        """Handle greeting messages"""
        company_name = self.company_service.get_company_name()
        greeting_response = self.company_service.generate_greeting_response(message)
        
        return {
            "response": greeting_response,
            "intent": "greeting",
            "confidence": intent_result.get("confidence", 0.95),
            "should_escalate": False,
            "escalation_reason": None,
            "priority": "low",
            "timestamp": datetime.now().isoformat()
        }
    
    def _handle_hr_query(self, message: str, intent_result: Dict) -> Dict:
        """Handle HR queries"""
        hr_response = self.company_service.handle_hr_query(message)
        contact_info = hr_response["contact"]
        
        response_text = f"""Thank you for your HR inquiry.

Our HR team is here to help:
• Contact: {contact_info['name']}
• Email: {contact_info['email']}
• Phone: {contact_info['phone']}

They will be happy to assist with your request."""
        
        if hr_response["faq_results"]:
            response_text += "\n\nRelevant information from our FAQ:\n"
            for faq in hr_response["faq_results"][:2]:
                response_text += f"• {faq.get('question', 'Q')}: {faq.get('answer', 'A')}\n"
        
        return {
            "response": response_text,
            "intent": "hr_query",
            "confidence": intent_result.get("confidence", 0.85),
            "should_escalate": True,
            "escalation_reason": "Routed to HR department",
            "priority": "medium",
            "contact": contact_info,
            "timestamp": datetime.now().isoformat()
        }
    
    def _handle_billing_query(self, message: str, intent_result: Dict) -> Dict:
        """Handle billing/refund queries"""
        billing_response = self.company_service.handle_billing_query(message)
        contact_info = billing_response["contact"]
        
        is_refund = "refund" in message.lower()
        
        response_text = f"""Thank you for your billing inquiry.

Our Finance team can assist:
• Contact: {contact_info['name']}
• Email: {contact_info['email']}
• Phone: {contact_info['phone']}

{"We take refund requests seriously and will review your case promptly." if is_refund else "We're ready to help with your billing questions."}"""
        
        if billing_response["faq_results"]:
            response_text += "\n\nQuick answers from our FAQ:\n"
            for faq in billing_response["faq_results"][:2]:
                response_text += f"• {faq.get('question', 'Q')}: {faq.get('answer', 'A')}\n"
        
        return {
            "response": response_text,
            "intent": "billing_issue",
            "confidence": intent_result.get("confidence", 0.90),
            "should_escalate": True,
            "escalation_reason": "Routed to Finance department",
            "priority": "high" if is_refund else "medium",
            "contact": contact_info,
            "timestamp": datetime.now().isoformat()
        }
    
    def _handle_support_query(self, message: str, intent_result: Dict) -> Dict:
        """Handle support issues"""
        support_response = self.company_service.handle_support_query(message)
        contact_info = support_response["contact"]
        
        is_urgent = any(word in message.lower() for word in ["urgent", "critical", "emergency", "asap"])
        
        response_text = f"""We're here to help with your issue.

Our Support team details:
• Lead: {contact_info['name']}
• Email: {contact_info['email']}
• Phone: {contact_info['phone']}

{"This will be marked as URGENT and routed immediately." if is_urgent else "We'll investigate and get back to you promptly."}"""
        
        if support_response["faq_results"]:
            response_text += "\n\nMay be helpful:\n"
            for faq in support_response["faq_results"][:2]:
                response_text += f"• {faq.get('question', 'Q')}\n"
        
        return {
            "response": response_text,
            "intent": "support_issue",
            "confidence": intent_result.get("confidence", 0.85),
            "should_escalate": True,
            "escalation_reason": "Routed to Support department",
            "priority": "high" if is_urgent else "medium",
            "contact": contact_info,
            "timestamp": datetime.now().isoformat()
        }
    
    def _mock_response_with_context(self, message: str, intent_result: Dict) -> Dict:
        """Generate mock response with company context when API not available"""
        company_name = self.company_service.get_company_name()
        support_email = self.company_service.get_support_email()
        
        response = f"""Thank you for contacting {company_name}.

We received your message and will get back to you shortly. 
For urgent matters, please reach out to {support_email}.

How else can we help?"""
        
        return {
            "response": response,
            "intent": intent_result.get("intent", "inquiry"),
            "confidence": 0.7,
            "should_escalate": False,
            "escalation_reason": None,
            "priority": intent_result.get("priority", "medium"),
            "timestamp": datetime.now().isoformat()
        }
    
    def generate_email_body(self, message_type: str, subject: str, body: str, 
                           sender_name: str = "", sender_title: str = "") -> str:
        """Generate professional email body"""
        
        email_templates = {
            "meeting": f"""Dear Team,

{body}

Meeting Details:
- Subject: {subject}
- Sent by: {sender_name} ({sender_title})
- Date: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

Please confirm your attendance.

Best regards,
{sender_name}
{sender_title}
Technovate Solutions Inc.""",
            
            "urgent": f"""⚠️ URGENT: {subject}

{body}

Action Required: Please attend to this matter immediately.

From: {sender_name} - {sender_title}
Time: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

Regards,
{sender_name}
Technovate Solutions Inc.""",
            
            "announcement": f"""ANNOUNCEMENT: {subject}

Dear Team,

{body}

Please note and act accordingly.

From: {sender_name} ({sender_title})
Date: {datetime.now().strftime("%Y-%m-%d")}

Best regards,
{sender_name}
Technovate Solutions Inc.""",
            
            "update": f"""Update: {subject}

Hello,

{body}

Please review and acknowledge receipt.

Sent by: {sender_name}, {sender_title}
Technovate Solutions Inc.""",
            
            "default": f"""{subject}

{body}

Sent by:
{sender_name}
{sender_title}
Technovate Solutions Inc."""
        }
        
        return email_templates.get(message_type, email_templates["default"])
    
    def _call_openai(self, system_prompt: str, user_prompt: str, 
                    max_tokens: int = None) -> str:
        """Call OpenAI API with error handling"""
        if not self.client:
            return "Mock response"
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=self.temperature,
                max_tokens=max_tokens or self.max_tokens,
                timeout=30
            )
            
            return response.choices[0].message.content.strip()
        except Exception as e:
            raise Exception(f"OpenAI API error: {str(e)}")
    
    def _parse_json_response(self, response: str) -> Optional[Dict]:
        """Extract JSON from response text"""
        try:
            # Try to find JSON in response
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
        except:
            pass
        return None
    
    # Mock responses for development/testing
    def _mock_response(self, message: str) -> Dict:
        """Generate mock response when API not available"""
        return {
            "response": f"Thank you for your message: '{message}'. We're here to help. How can I assist you further?",
            "intent": "inquiry",
            "confidence": 0.7,
            "should_escalate": False,
            "escalation_reason": None,
            "priority": "medium",
            "timestamp": datetime.now().isoformat()
        }
    
    def _mock_intent_detection(self, message: str) -> Dict:
        """Mock intent detection"""
        message_lower = message.lower()
        
        if any(word in message_lower for word in ["refund", "money", "payment"]):
            return {"intent": "refund", "confidence": 0.9, "requires_escalation": True}
        elif any(word in message_lower for word in ["urgent", "asap", "critical", "emergency"]):
            return {"intent": "urgent", "confidence": 0.9, "requires_escalation": True}
        elif any(word in message_lower for word in ["meeting", "schedule", "call", "appointment"]):
            return {"intent": "meeting", "confidence": 0.85, "requires_escalation": False}
        elif any(word in message_lower for word in ["help", "support", "assist", "issue"]):
            return {"intent": "support", "confidence": 0.8, "requires_escalation": False}
        else:
            return {"intent": "inquiry", "confidence": 0.7, "requires_escalation": False}
    
    def _mock_escalation_check(self, message: str) -> Dict:
        """Mock escalation check"""
        message_lower = message.lower()
        escalation_keywords = ["refund", "urgent", "critical", "emergency", "angry", "furious"]
        
        should_escalate = any(kw in message_lower for kw in escalation_keywords)
        priority = "high" if should_escalate else "low"
        
        return {
            "should_escalate": should_escalate,
            "reason": "Message contains escalation keywords" if should_escalate else None,
            "priority": priority
        }
    
    def _mock_smart_replies(self, message: str) -> Dict[str, str]:
        """Mock smart replies"""
        return {
            "formal": "Thank you for your inquiry. We appreciate your message and will address your concerns promptly.",
            "short": "Thank you. We'll help!",
            "friendly": "Thanks for reaching out! We're here to help! 😊"
        }
    
    def _mock_email_body(self, from_name: str, recipient_name: str, purpose: str) -> str:
        """Mock email body"""
        return f"""Dear {recipient_name},

I hope this message finds you well. I'm writing to {purpose}.

Please let me know if you have any questions or need further assistance.

Best regards,
{from_name}
"""

# Global AI engine instance
ai_engine = None

def get_ai_engine() -> AIResponseEngine:
    """Get or create AI engine instance"""
    global ai_engine
    if ai_engine is None:
        ai_engine = AIResponseEngine()
    return ai_engine

