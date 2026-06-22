"""
Intent Parser - Detects user intent and routes to appropriate handlers
Supports: greeting, hr_query, support_issue, billing_issue, general inquiry
"""
import re
from typing import Dict, List, Tuple


class IntentParser:
    """Parses user messages to detect intent"""

    # Intent categories
    GREETING = "greeting"
    HR_QUERY = "hr_query"
    SUPPORT_ISSUE = "support_issue"
    BILLING_ISSUE = "billing_issue"
    SALES_INQUIRY = "sales_inquiry"
    GENERAL = "general"
    UNKNOWN = "unknown"

    def __init__(self):
        self.intent_keywords = {
            self.GREETING: [
                "hello", "hi", "hey", "good morning", "good afternoon",
                "good evening", "greetings", "howdy", "welcome", "sup"
            ],
            self.HR_QUERY: [
                "hr", "human resources", "employment", "benefits", "payroll",
                "leave", "vacation", "sick day", "hiring", "job", "career",
                "hr manager", "sarah johnson", "employment question"
            ],
            self.SUPPORT_ISSUE: [
                "issue", "problem", "help", "error", "bug", "not working",
                "crash", "feature request", "support", "technical issue",
                "can't", "cannot", "doesn't work", "broken"
            ],
            self.BILLING_ISSUE: [
                "invoice", "payment", "refund", "bill", "charge", "subscription",
                "pricing", "cost", "billing", "financial", "money", "pay",
                "david martinez", "finance", "billing issue"
            ],
            self.SALES_INQUIRY: [
                "quote", "proposal", "meeting", "demo", "trial", "contract",
                "deal", "sales", "partnership", "pricing inquiry", "jessica williams"
            ]
        }

    def parse(self, message: str) -> Dict:
        """
        Parse message and detect intent
        Returns: {intent, confidence, requires_escalation, category}
        """
        message_lower = message.lower().strip()

        # Check for greeting
        if self._is_greeting(message_lower):
            return {
                "intent": self.GREETING,
                "confidence": 0.95,
                "requires_escalation": False,
                "category": "greeting",
                "action": "greet"
            }

        # Check for HR query
        if self._is_hr_query(message_lower):
            return {
                "intent": self.HR_QUERY,
                "confidence": 0.85,
                "requires_escalation": True,
                "category": "hr",
                "action": "route_to_hr"
            }

        # Check for billing issue
        if self._is_billing_query(message_lower):
            escalate = "refund" in message_lower or "urgent" in message_lower
            return {
                "intent": self.BILLING_ISSUE,
                "confidence": 0.90,
                "requires_escalation": escalate,
                "category": "billing",
                "action": "route_to_finance"
            }

        # Check for support issue
        if self._is_support_query(message_lower):
            escalate = "urgent" in message_lower or "critical" in message_lower or "emergency" in message_lower
            return {
                "intent": self.SUPPORT_ISSUE,
                "confidence": 0.85,
                "requires_escalation": escalate,
                "category": "support",
                "action": "route_to_support"
            }

        # Check for sales inquiry
        if self._is_sales_query(message_lower):
            return {
                "intent": self.SALES_INQUIRY,
                "confidence": 0.80,
                "requires_escalation": True,
                "category": "sales",
                "action": "route_to_sales"
            }

        # Default to general inquiry
        return {
            "intent": self.GENERAL,
            "confidence": 0.70,
            "requires_escalation": False,
            "category": "general",
            "action": "respond_general"
        }

    def _is_greeting(self, message: str) -> bool:
        """Check if message is a greeting"""
        greetings = self.intent_keywords[self.GREETING]
        # Check if message starts with greeting keyword
        for greeting in greetings:
            if message.startswith(greeting):
                return True
            # Also match standalone greetings (e.g., "Hi", "Hello")
            if message in greetings or message + "!" in greetings:
                return True
        return False

    def _is_hr_query(self, message: str) -> bool:
        """Check if message is HR-related"""
        keywords = self.intent_keywords[self.HR_QUERY]
        return self._has_keywords(message, keywords, threshold=1)

    def _is_support_query(self, message: str) -> bool:
        """Check if message is support-related"""
        keywords = self.intent_keywords[self.SUPPORT_ISSUE]
        return self._has_keywords(message, keywords, threshold=1)

    def _is_billing_query(self, message: str) -> bool:
        """Check if message is billing-related"""
        keywords = self.intent_keywords[self.BILLING_ISSUE]
        return self._has_keywords(message, keywords, threshold=1)

    def _is_sales_query(self, message: str) -> bool:
        """Check if message is sales-related"""
        keywords = self.intent_keywords[self.SALES_INQUIRY]
        return self._has_keywords(message, keywords, threshold=1)

    def _has_keywords(self, message: str, keywords: List[str], threshold: int = 1) -> bool:
        """Check if message contains required number of keywords"""
        count = sum(1 for keyword in keywords if keyword in message)
        return count >= threshold

    def get_escalation_priority(self, message: str) -> str:
        """Determine escalation priority"""
        message_lower = message.lower()

        if any(word in message_lower for word in ["urgent", "emergency", "asap", "critical"]):
            return "high"
        elif any(word in message_lower for word in ["refund", "cancel", "angry", "complaint"]):
            return "medium"
        else:
            return "low"

    def extract_entities(self, message: str) -> Dict:
        """Extract useful entities from message"""
        return {
            "has_email": "@" in message,
            "has_phone": bool(re.search(r"\d{3}[-.\d]{7,}", message)),
            "has_money": bool(re.search(r"\$\d+|refund|payment", message.lower())),
            "has_urgency": bool(re.search(r"urgent|asap|emergency|critical", message.lower())),
        }


# Global instance
_intent_parser = None


def get_intent_parser() -> IntentParser:
    """Get or create intent parser instance"""
    global _intent_parser
    if _intent_parser is None:
        _intent_parser = IntentParser()
    return _intent_parser
