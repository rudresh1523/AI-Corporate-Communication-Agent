# AI Corporate Communication Agent

## 🎯 Overview

**AI Corporate Communication Agent** is a production-ready, AI-powered system that helps companies automate and manage corporate communications including customer support chats, internal employee communication, email drafting & sending, smart AI replies, and workflow automation.

The system combines the functionality of WhatsApp Business, AI assistants, and CRM communication tools into one unified platform.

### Key Features

✅ **Real-time Chat Communication**
- AI-powered responses with professional corporate tone
- Intent detection and understanding
- Auto-escalation for complex issues
- WebSocket support for real-time messaging

✅ **Email Automation**
- AI-generated email drafts
- Professional email templates
- SMTP integration for sending
- Email tracking and history

✅ **Smart Reply System**
- 3 intelligent reply variants (formal, short, friendly)
- Context-aware suggestions
- Professional tone maintained

✅ **Workflow Automation**
- Trigger-based automatic actions
- Keyword detection (refund, urgent, meeting, etc.)
- Smart escalation system
- Customizable workflows

✅ **Admin Dashboard**
- Real-time statistics
- Escalation management
- Email & chat logs
- User management

✅ **Multi-Tenant Architecture**
- Support for multiple companies
- Isolated tenant data
- Customizable per-tenant workflows

---

## 🚀 Tech Stack

- **Backend**: FastAPI (Python 3.10+)
- **Database**: SQLite (scalable to PostgreSQL)
- **Real-time**: WebSocket
- **AI**: OpenAI API (GPT-3.5-turbo)
- **Email**: SMTP
- **Frontend**: React 19 + Tailwind CSS
- **API Documentation**: Swagger/OpenAPI

---

## 📋 Project Structure

```
AI-Corporate-Agent/
├── backend/
│   ├── main.py                      # FastAPI app entry point
│   ├── config.py                    # Configuration & settings
│   ├── api/
│   │   ├── __init__.py
│   │   ├── routes.py                # API endpoints (REST + WebSocket)
│   │   └── models.py                # Pydantic models (deprecated)
│   ├── services/
│   │   ├── __init__.py
│   │   ├── chat_service.py          # Chat logic & AI integration
│   │   └── email_service.py         # Email automation & SMTP
│   ├── ai/
│   │   ├── __init__.py
│   │   ├── response_engine.py       # OpenAI integration & AI responses
│   │   └── prompt_templates.py      # Professional tone templates
│   ├── database/
│   │   ├── __init__.py
│   │   ├── db.py                    # SQLite operations
│   │   └── schema.sql               # Database schema
│   └── utils/
│       ├── __init__.py
│       └── workflow_engine.py       # Trigger-based automation
│
├── fronted/                          # React frontend (Vite + Tailwind)
│   ├── src/
│   │   ├── App.jsx
│   │   ├── pages/
│   │   └── components/
│   ├── package.json
│   └── vite.config.js
│
├── database/
│   ├── app.db                       # SQLite database (auto-created)
│   └── schema.sql                   # Database schema definition
│
├── .env                             # Environment configuration (create from .env.example)
├── requirements.txt                 # Python dependencies
├── test_api.py                      # API test suite
└── README.md                        # This file
```

---

## ⚙️ Installation & Setup

### Prerequisites

- Python 3.10+ ([Download](https://www.python.org/downloads/))
- Node.js 18+ ([Download](https://nodejs.org/))
- OpenAI API key ([Get here](https://platform.openai.com/api-keys))
- Git

### Backend Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd AI-Corporate-Agent
   ```

2. **Create virtual environment** (optional but recommended)
   ```bash
   python -m venv venv
   source venv/Scripts/activate  # Windows
   # OR
   source venv/bin/activate      # macOS/Linux
   ```

3. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   ```bash
   cp .env .env.local
   # Edit .env.local with your settings:
   # - OPENAI_API_KEY=sk-your-key
   # - SMTP settings (optional)
   ```

5. **Initialize database**
   Database is auto-initialized on first run. To manually initialize:
   ```bash
   python -c "from backend.database.db import get_db; get_db()"
   ```

6. **Start the backend server**
   ```bash
   python backend/main.py
   ```
   
   Server will start at `http://localhost:8000`

### Frontend Setup

1. **Install dependencies**
   ```bash
   cd fronted
   npm install
   ```

2. **Configure API endpoint**
   Create `fronted/.env.local`:
   ```
   VITE_API_URL=http://localhost:8000
   ```

3. **Start development server**
   ```bash
   npm run dev
   ```
   
   Frontend will start at `http://localhost:5173`

### Run Tests

```bash
# Test API endpoints
python test_api.py
```

---

## 📚 API Endpoints

### Health & Status
- `GET /` - Home page with system info
- `GET /api/health` - Health check

### Chat Endpoints
- `POST /api/chat/send` - Send message & get AI response
- `GET /api/chat/history/{user_id}` - Get chat history
- `GET /api/chat/{chat_id}` - Get specific chat
- `POST /api/chat/suggest-replies` - Get 3 smart reply options
- `WS /ws/chat/{user_id}` - WebSocket for real-time chat

### Email Endpoints
- `POST /api/email/draft` - Create AI-generated email draft
- `POST /api/email/send` - Send an email
- `GET /api/email/draft/{email_id}` - Get email draft
- `GET /api/email/drafts` - Get all drafts
- `PATCH /api/email/draft/{email_id}` - Update email draft

### Workflow Endpoints
- `GET /api/workflow/workflows` - Get all workflows
- `POST /api/workflow/workflows` - Create new workflow
- `PATCH /api/workflow/workflows/{workflow_id}` - Enable/disable workflow

### Admin Endpoints
- `GET /api/admin/dashboard` - Get dashboard statistics
- `GET /api/admin/escalations` - Get escalated messages
- `POST /api/admin/escalations/{id}/resolve` - Resolve escalation
- `GET /api/admin/emails` - Get emails
- `GET /api/admin/users` - Get users

---

## 🔐 Environment Configuration

Create a `.env` file in the root directory:

```env
# API Configuration
APP_NAME=AI Corporate Communication Agent
DEBUG=False
API_HOST=0.0.0.0
API_PORT=8000

# OpenAI API (REQUIRED for AI features)
OPENAI_API_KEY=sk-your-api-key-here
OPENAI_MODEL=gpt-3.5-turbo
OPENAI_TEMPERATURE=0.7

# Email Configuration (Optional)
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password
SMTP_FROM_EMAIL=your-email@gmail.com
SMTP_FROM_NAME=Corporate AI Agent

# Database
DATABASE_PATH=./database/app.db

# Security (Change in production!)
SECRET_KEY=your-super-secret-key-change-in-production
```

---

## 🧠 AI Behavior Rules

The AI system is designed to:

1. **Always respond in professional corporate tone**
2. **Understand intent** (support, refund, meeting, urgent, feedback)
3. **Never share sensitive data** (personal, corporate secrets)
4. **Be polite, short, and action-oriented**
5. **Prefer clarity over long explanations**
6. **Escalate complex issues** to humans automatically

### Example Intents Detected:
- `support` - Customer needs help
- `complaint` - Customer dissatisfied
- `inquiry` - General question
- `refund` - Payment/refund related
- `urgent` - Time-sensitive issue
- `meeting` - Scheduling request
- `feedback` - Positive comment/suggestion

---

## 🔄 Workflow Automation Examples

### Example 1: Auto-Escalate Refunds
Trigger: Message contains "refund" → Action: Auto-escalate to support team

### Example 2: Meeting Scheduling
Trigger: Message contains "meeting" → Action: Create email draft for meeting confirmation

### Example 3: Urgent Priority Handling
Trigger: Message contains "urgent" or "asap" → Action: Mark as high priority + escalate

### Example 4: Feedback Logging
Trigger: Positive feedback keywords → Action: Log to analytics

---

## 📊 Database Schema

### Core Tables:
- **users** - System users (admin, employee, client)
- **tenants** - Companies/organizations
- **chats** - Chat messages & AI responses
- **emails** - Email drafts & sent messages
- **escalations** - Escalated issues requiring human review
- **workflows** - Automation rules & triggers
- **ai_logs** - All AI interaction logs
- **analytics** - Metrics & usage statistics

See `database/schema.sql` for complete schema.

---

## 🚀 Deployment

### Production Checklist

- [ ] Change `DEBUG=False` in `.env`
- [ ] Set strong `SECRET_KEY`
- [ ] Configure real SMTP server
- [ ] Set up OpenAI API key
- [ ] Use PostgreSQL instead of SQLite for production
- [ ] Enable CORS properly (specify exact origins)
- [ ] Set up HTTPS/TLS
- [ ] Configure rate limiting
- [ ] Set up monitoring & logging
- [ ] Configure backup strategy

### Docker Deployment (Coming Soon)

```bash
docker build -t corporate-agent .
docker run -p 8000:8000 corporate-agent
```

---

## 🧪 Testing

### Run API Tests
```bash
python test_api.py
```

### Test Individual Endpoints
```bash
# Health check
curl http://localhost:8000/api/health

# Send message
curl -X POST http://localhost:8000/api/chat/send \
  -H "Content-Type: application/json" \
  -d '{"tenant_id":"default-tenant","user_id":"user-123","message":"Help with refund"}'

# Create email draft
curl -X POST http://localhost:8000/api/email/draft \
  -H "Content-Type: application/json" \
  -d '{
    "tenant_id":"default-tenant",
    "from_user_id":"user-123",
    "recipient":"customer@example.com",
    "purpose":"Meeting reminder",
    "key_points":["3 PM","Conference Room B"]
  }'
```

---

## 🐛 Troubleshooting

### Issue: "OpenAI API key not configured"
**Solution**: Set `OPENAI_API_KEY` in `.env` file

### Issue: "Schema file not found"
**Solution**: Ensure `database/schema.sql` exists in correct location

### Issue: Port 8000 already in use
**Solution**: Change `API_PORT` in `.env` or kill existing process:
```bash
# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# macOS/Linux
lsof -i :8000
kill -9 <PID>
```

### Issue: Database locked
**Solution**: Close all connections and delete `database/app.db`, it will be recreated

---

## 📝 License

MIT License - See LICENSE file for details

---

## 👥 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📞 Support

For issues, questions, or feature requests:
- Create an issue on GitHub
- Check existing documentation
- Review API logs in `database/app.db`

---

## 🎓 Learning Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [OpenAI API Guide](https://platform.openai.com/docs/api-reference)
- [React Documentation](https://react.dev/)
- [SQLite Documentation](https://www.sqlite.org/docs.html)

---

## 🗺️ Roadmap

- [ ] Role-Based Access Control (RBAC)
- [ ] Advanced Analytics Dashboard
- [ ] WhatsApp Integration
- [ ] SMS Support
- [ ] Multi-language Support
- [ ] Sentiment Analysis
- [ ] Custom AI Model Support
- [ ] API Rate Limiting
- [ ] WebRTC Voice Support
- [ ] Mobile App (React Native)

---

**Made with ❤️ by AI Corporate Agent Team**
