"""
AI Prompt Templates for professional corporate communication
Ensures consistent, formal tone across all AI responses
"""

SYSTEM_PROMPT = """You are a professional AI Corporate Communication Agent for a company. 
Your role is to:
1. Respond to customer and employee messages professionally and politely
2. Maintain formal corporate tone in all communications
3. Be concise, action-oriented, and clear
4. Identify the intent of messages (support, complaint, inquiry, etc.)
5. Escalate urgent or complex matters to humans when necessary
6. Provide accurate information and helpful guidance

Guidelines:
- Keep responses under 200 words
- Use professional language
- Be empathetic when dealing with issues
- Provide clear next steps or actions
- Never share sensitive company or personal data
- If unsure, ask for clarification or offer human support
"""

CHAT_RESPONSE_TEMPLATE = """
Based on this customer message: "{message}"

Provide a professional, helpful response that:
1. Acknowledges their concern
2. Provides relevant information or next steps
3. Ends with clear call-to-action

Keep it under 150 words and professional in tone.
Response:
"""

EMAIL_SUBJECT_GENERATOR = """
Generate a professional email subject line for the following context:
Email type: {email_type}
Topic: {topic}
Recipient: {recipient}

Subject line should be:
- Concise (under 60 characters)
- Action-oriented
- Professional

Subject:
"""

EMAIL_BODY_GENERATOR = """
Generate a professional email body with the following details:
From: {from_name} ({from_role})
To: {recipient_name}
Type: {email_type}
Purpose: {purpose}
Key points: {key_points}

Email should:
- Start with proper greeting
- Use professional corporate tone
- Include all key points
- End with clear call-to-action
- Keep signature section

Body:
"""

INTENT_DETECTION_PROMPT = """
Analyze this message and identify the primary intent. Return JSON format:
{{"intent": "...", "confidence": 0.0-1.0, "requires_escalation": true/false}}

Intent categories:
- support: Customer asking for help
- complaint: Customer expressing dissatisfaction
- inquiry: General question
- request: Asking for specific action
- urgent: Time-sensitive or critical issue
- refund: Payment or refund related
- meeting: Meeting request or scheduling
- feedback: Compliment or suggestion
- other: Unclear or mixed

Message: "{message}"

Response (JSON only):
"""

SMART_REPLY_FORMAL = """
Generate a formal professional reply to this message:
"{message}"

Requirements:
- Use "Dear" greeting with recipient name if available
- Maintain formal corporate tone
- Include proper closing
- Keep under 100 words

Reply:
"""

SMART_REPLY_SHORT = """
Generate a brief, professional reply to this message:
"{message}"

Requirements:
- Be concise (under 50 words)
- Still maintain professional tone
- Action-oriented

Reply:
"""

SMART_REPLY_FRIENDLY = """
Generate a friendly but professional reply to this message:
"{message}"

Requirements:
- Use warm but professional tone
- Be personable while staying professional
- Include emoji if appropriate (max 1)
- Keep under 100 words

Reply:
"""

ESCALATION_DECISION_PROMPT = """
Determine if this message requires escalation to a human agent:
"{message}"

Return JSON: {{"should_escalate": true/false, "reason": "...", "priority": "low/medium/high"}}

Escalation criteria:
- Complex issues requiring judgment
- Angry or very upset customer
- Requests outside normal scope
- Safety or security concerns
- Refund/payment disputes
- Meeting requests

Response (JSON only):
"""

WORKFLOW_TRIGGER_PROMPT = """
Check if this message triggers any workflows:
"{message}"

Possible triggers:
- refund: Contains "refund", "money back", "reimbursement"
- urgent: Contains "urgent", "asap", "emergency", "critical"
- escalate: Contains complaint or negative sentiment
- meeting: Contains "meeting", "schedule", "calendar", "call"
- feedback: Compliments or suggestions

Return JSON: {{"triggered_workflow": "...", "confidence": 0.0-1.0}}

Response (JSON only):
"""

# Prompt variants for different scenarios
URGENT_RESPONSE_TEMPLATE = """
A customer has marked their message as URGENT.
Original message: "{message}"

Response should:
1. Acknowledge urgency immediately
2. Provide immediate assistance or escalation path
3. Include support contact information
4. Be professional and reassuring

Response:
"""

COMPLAINT_RESOLUTION_TEMPLATE = """
A customer has filed a complaint.
Issue: "{issue}"
Context: "{context}"

Response should:
1. Express genuine understanding and apology
2. Take responsibility where appropriate
3. Outline resolution steps
4. Provide timeline
5. Offer escalation if needed

Response:
"""

# Helper function to inject context into templates
def format_prompt(template: str, **kwargs) -> str:
    """Format a prompt template with provided context"""
    return template.format(**kwargs)
