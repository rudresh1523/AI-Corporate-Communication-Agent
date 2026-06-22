# Quick Start Guide - AI Corporate Agent (Enhanced)

## ⚡ 5-Minute Setup

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Start Backend
```bash
python backend/main.py
```
✅ Server ready at `http://localhost:8000`

### Step 3: Test System
```bash
python test_api_comprehensive.py
```
✅ All 6 tests should pass

---

## 🧪 Quick Test Commands

### Test 1: Greeting
```bash
curl -X POST http://localhost:8000/api/chat/send \
  -H "Content-Type: application/json" \
  -d '{"tenant_id":"default-tenant","user_id":"user-1","message":"Hello!"}'
```

**Expected Response:**
```json
{
  "intent": "greeting",
  "ai_response": "Welcome to Technovate Solutions Inc.! ...",
  "should_escalate": false
}
```

### Test 2: HR Query
```bash
curl -X POST http://localhost:8000/api/chat/send \
  -H "Content-Type: application/json" \
  -d '{"tenant_id":"default-tenant","user_id":"user-2","message":"Who is HR manager?"}'
```

**Expected Response:**
```json
{
  "intent": "hr_query",
  "ai_response": "Thank you for your HR inquiry...",
  "should_escalate": true
}
```

### Test 3: Support Issue
```bash
curl -X POST http://localhost:8000/api/chat/send \
  -H "Content-Type: application/json" \
  -d '{"tenant_id":"default-tenant","user_id":"user-3","message":"Critical bug in the system"}'
```

**Expected Response:**
```json
{
  "intent": "support_issue",
  "priority": "high",
  "should_escalate": true
}
```

### Test 4: Refund Request
```bash
curl -X POST http://localhost:8000/api/chat/send \
  -H "Content-Type: application/json" \
  -d '{"tenant_id":"default-tenant","user_id":"user-4","message":"I need a refund"}'
```

**Expected Response:**
```json
{
  "intent": "billing_issue",
  "priority": "high",
  "should_escalate": true
}
```

### Test 5: Email Draft
```bash
curl -X POST http://localhost:8000/api/email/draft \
  -H "Content-Type: application/json" \
  -d '{
    "tenant_id":"default-tenant",
    "from_user_id":"emp-002",
    "recipient":"client@acme.com",
    "purpose":"Follow-up on your issue",
    "key_points":["Issue fixed","Testing complete"],
    "email_type":"followup"
  }'
```

**Expected Response:**
```json
{
  "subject": "Follow-up: Follow-up on your issue",
  "body": "Dear Client,\n\nFollow-up on your issue\n\n...",
  "status": "draft"
}
```

---

## 🎯 What's New?

### ✅ Intelligent Intent Detection
- Greetings, HR queries, support issues, billing, sales inquiries

### ✅ Company Data Integration
- Employee directory, client list, FAQ database
- Automatic routing to right department

### ✅ Professional Responses
- Company name in greetings
- Contact information in routing responses
- Proper escalation for urgent issues

### ✅ Email Formatting
- Short, concise emails
- Bullet points for clarity
- Professional signatures

---

## 📊 API Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/health` | GET | System status |
| `/api/chat/send` | POST | Send message & get AI response |
| `/api/chat/history/{user_id}` | GET | Get chat history |
| `/api/email/draft` | POST | Create email draft |
| `/api/email/send` | POST | Send email |
| `/api/admin/dashboard` | GET | Admin statistics |

---

## 🔍 Intent Types

```
greeting     → "Hi", "Hello"
hr_query     → "HR", "benefits", "employment"
support_issue → "bug", "help", "problem"
billing_issue → "refund", "invoice", "payment"
sales_inquiry → "quote", "demo", "meeting"
general      → Other queries
```

---

## 📝 Customization

### Update Company Data
Edit `backend/data/company_data.json`:
- Add/remove employees
- Update departments
- Add clients
- Modify FAQ

### Add Custom Responses
Edit `backend/ai/intent_parser.py`:
- Add keywords to intent categories
- Customize priority detection
- Add new intent types

---

## 🐛 Troubleshooting

| Issue | Solution |
|-------|----------|
| "Port 8000 in use" | Change `API_PORT` in `.env` |
| "Company data not found" | Check `backend/data/company_data.json` exists |
| "API not responding" | Check backend is running, check logs |
| "Intent not detected" | Check keywords in `intent_parser.py` |

---

## 📚 More Information

- See `UPGRADE_GUIDE.md` for detailed improvements
- See `README.md` for full documentation
- Run `test_improvements.py` to validate system

---

**Status:** ✅ System is production-ready
