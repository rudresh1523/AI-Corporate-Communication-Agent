# AI Corporate Communication Agent - Setup Guide

## 📋 Quick Start (5 minutes)

### Option 1: Using Command Line

**Backend Setup:**
```bash
# 1. Navigate to project directory
cd AI-Corporate-Agent

# 2. Install Python dependencies
pip install -r requirements.txt

# 3. Start the backend server
python backend/main.py
```

Backend will run at: `http://localhost:8000`

**Frontend Setup (in another terminal):**
```bash
# 1. Navigate to frontend directory
cd fronted

# 2. Install dependencies
npm install

# 3. Create environment file
cp .env.example .env.local

# 4. Start development server
npm run dev
```

Frontend will run at: `http://localhost:5173`

### Option 2: VS Code (Recommended)

1. **Open the project in VS Code**
2. **Open 2 terminals** (Terminal → Split Terminal)

**Terminal 1 (Backend):**
```bash
python backend/main.py
```

**Terminal 2 (Frontend):**
```bash
cd fronted && npm install && npm run dev
```

---

## 🔧 Detailed Setup Steps

### Prerequisites Check

Verify you have the required tools:

```bash
# Check Python version
python --version  # Should be 3.10+

# Check Node/npm version
node --version    # Should be 18+
npm --version     # Should be 10+
```

If not installed:
- [Python](https://www.python.org/downloads/)
- [Node.js](https://nodejs.org/en/download/)

---

## 🚀 Running the Application

### Step 1: Backend Setup

```bash
# Navigate to project root
cd AI-Corporate-Agent

# Create virtual environment (optional)
python -m venv venv
source venv/bin/activate  # macOS/Linux
# OR
venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env .env.local
# Edit .env.local with your OpenAI API key and other settings
```

**Configure .env.local:**
```env
# REQUIRED: Get from https://platform.openai.com/api-keys
OPENAI_API_KEY=sk-your-key-here

# OPTIONAL: For email features
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password
SMTP_FROM_EMAIL=your-email@gmail.com
```

**Start the Backend:**
```bash
python backend/main.py
```

You should see:
```
[OK] Database initialized: ./database/app.db
[START] Starting AI Corporate Communication Agent...
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000
```

✅ Backend is running at `http://localhost:8000`

---

### Step 2: Frontend Setup

**In a new terminal:**

```bash
# Navigate to frontend directory
cd fronted

# Install dependencies
npm install

# Create environment file
cp .env.example .env.local

# Start development server
npm run dev
```

You should see:
```
Local:   http://localhost:5173/
```

✅ Frontend is running at `http://localhost:5173`

---

### Step 3: Verify Everything Works

**Test Backend API:**
```bash
# In another terminal
python test_api.py
```

Should show:
```
[PASS] Health Check
[PASS] Send Message
[PASS] Email Draft
[PASS] Dashboard Stats
Passed: 4/4
```

**Test Frontend:**
1. Open http://localhost:5173 in your browser
2. You should see the home page
3. Click "Start Chatting" or "View Dashboard"

---

## 📁 Project Structure Quick Reference

```
AI-Corporate-Agent/
├── backend/
│   ├── main.py                 ← Start here
│   ├── config.py               ← Configuration
│   ├── api/routes.py           ← API Endpoints
│   ├── services/               ← Business logic
│   ├── ai/                     ← AI & LLM integration
│   ├── database/               ← SQLite
│   └── utils/                  ← Utilities
├── fronted/
│   ├── src/
│   │   ├── pages/              ← Page components
│   │   ├── App.jsx             ← Main app
│   │   └── main.jsx            ← Entry point
│   └── package.json
├── database/
│   ├── app.db                  ← SQLite file (auto-created)
│   └── schema.sql              ← Database schema
├── .env                        ← Configuration file
├── requirements.txt            ← Python dependencies
└── README.md                   ← Full documentation
```

---

## 🔑 Environment Variables Explained

### Backend (.env)

| Variable | Required | Description |
|----------|----------|-------------|
| `OPENAI_API_KEY` | ✅ Yes | OpenAI API key for AI features |
| `SMTP_USERNAME` | ❌ No | Email account for SMTP |
| `SMTP_PASSWORD` | ❌ No | Email password or app password |
| `DEBUG` | ❌ No | Enable debug mode (False for production) |
| `API_PORT` | ❌ No | Backend port (default: 8000) |

### Frontend (.env.local)

| Variable | Required | Description |
|----------|----------|-------------|
| `VITE_API_URL` | ✅ Yes | Backend URL (http://localhost:8000) |

---

## 🧪 Testing

### Test All Endpoints

```bash
python test_api.py
```

### Test Individual Endpoints

**Health Check:**
```bash
curl http://localhost:8000/api/health
```

**Send Message:**
```bash
curl -X POST http://localhost:8000/api/chat/send \
  -H "Content-Type: application/json" \
  -d '{"tenant_id":"default-tenant","user_id":"user1","message":"Hello"}'
```

**Create Email Draft:**
```bash
curl -X POST http://localhost:8000/api/email/draft \
  -H "Content-Type: application/json" \
  -d '{
    "tenant_id":"default-tenant",
    "from_user_id":"user1",
    "recipient":"test@example.com",
    "purpose":"Test email",
    "key_points":["Point 1","Point 2"]
  }'
```

---

## 🐛 Troubleshooting

### Backend Issues

**Error: "OpenAI API key not configured"**
- Set `OPENAI_API_KEY` in `.env` file
- Without it, the system uses mock responses

**Error: "Port 8000 already in use"**
```bash
# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# macOS/Linux
lsof -i :8000
kill -9 <PID>
```

**Error: "Database initialization failed"**
```bash
# Delete database and restart (it will be recreated)
rm database/app.db
python backend/main.py
```

**Error: Dependencies not installing**
```bash
# Try upgrading pip
pip install --upgrade pip
pip install -r requirements.txt
```

### Frontend Issues

**Error: "Cannot GET http://localhost:5173"**
- Make sure frontend dev server is running
- Run `npm run dev` in `fronted/` directory

**Error: "API requests failing"**
- Verify backend is running at http://localhost:8000
- Check `VITE_API_URL` in `fronted/.env.local`
- Check browser console for CORS errors

**Error: "Module not found"**
```bash
# Reinstall dependencies
cd fronted
rm -rf node_modules
npm install
npm run dev
```

---

## 📚 Using the Application

### Chat Interface (`/chat`)
1. Type a message
2. Get instant AI-powered response
3. View detected intent and confidence
4. Auto-escalate if needed

**Example Messages:**
- "I need help with a refund" (triggers escalation)
- "Schedule a meeting for next Monday" (triggers meeting workflow)
- "Your service is excellent!" (logs as positive feedback)

### Email Assistant (`/email`)
1. Enter recipient email
2. Choose email type
3. Provide purpose and key points
4. AI generates professional draft
5. Review and send

### Admin Dashboard (`/dashboard`)
- View real-time statistics
- Monitor pending escalations
- Track sent emails
- Auto-refreshes every 5 seconds

---

## 🔐 Security Notes

### Before Production:

1. **Never commit `.env` to git**
   ```bash
   echo ".env" >> .gitignore
   ```

2. **Change `SECRET_KEY` in production**
   ```env
   SECRET_KEY=your-very-secure-random-string
   ```

3. **Use strong, unique API keys**
4. **Enable HTTPS/TLS**
5. **Set up proper CORS**
6. **Use PostgreSQL instead of SQLite**
7. **Add authentication/authorization**
8. **Enable rate limiting**

---

## 📊 Database

SQLite database is automatically created at `database/app.db`

**To inspect database:**
```bash
# Using sqlite3 CLI
sqlite3 database/app.db

# View tables
.tables

# View schema
.schema

# Query
SELECT * FROM chats LIMIT 5;
```

---

## 🚀 Next Steps

After setup:

1. ✅ Test the health endpoint
2. ✅ Send a test message via chat
3. ✅ Generate an email draft
4. ✅ View statistics on dashboard
5. ✅ Test with your OpenAI API key

---

## 📖 Further Reading

- [Backend API Documentation](./README.md)
- [FastAPI Official Docs](https://fastapi.tiangolo.com/)
- [React Documentation](https://react.dev/)
- [OpenAI API Guide](https://platform.openai.com/docs)

---

## 💡 Tips

- **Development**: Keep both terminals open and use `npm run dev` for hot reload
- **Debugging**: Check browser console for frontend errors, terminal for backend errors
- **Testing**: Use `test_api.py` to verify endpoints before frontend development
- **Email**: Without SMTP config, emails are logged to console

---

## ❓ Need Help?

- Check the troubleshooting section above
- Review the README.md for feature documentation
- Check backend logs for detailed error messages
- Ensure all prerequisites are installed correctly

---

**You're all set! Happy coding! 🎉**
