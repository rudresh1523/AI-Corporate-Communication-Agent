"""
AI Corporate Communication Agent - Main Application
FastAPI application with WebSocket support for real-time communication
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.config import settings
from backend.database.db import get_db, Database
from backend.api.routes import router, email_router, workflow_router, admin_router

# Lifespan context manager for startup/shutdown
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print("[START] Starting AI Corporate Communication Agent...")
    db = get_db()
    print("[OK] Database initialized")
    yield
    # Shutdown
    db.close()
    print("[SHUTDOWN] Application shutdown")

# Create FastAPI app
app = FastAPI(
    title="AI Corporate Communication Agent",
    description="Production-ready AI-powered corporate communication system",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(router)
app.include_router(email_router)
app.include_router(workflow_router)
app.include_router(admin_router)

# Root endpoint
@app.get("/")
def home():
    """Home endpoint with system info"""
    return {
        "project": "AI Corporate Communication Agent",
        "status": "Running Successfully",
        "version": "1.0.0",
        "endpoints": {
            "health": "/api/health",
            "chat": "/api/chat/send",
            "email": "/api/email/draft",
            "workflows": "/api/workflow/workflows",
            "admin": "/api/admin/dashboard"
        }
    }

# 404 handler
@app.get("/docs", include_in_schema=False)
async def swagger_ui():
    """Swagger API documentation"""
    pass

if __name__ == "__main__":
    import uvicorn
    
    print(f"""
    [GOAL] AI Corporate Communication Agent Starting...
    [HOST] Host: {settings.API_HOST}
    [PORT] Port: {settings.API_PORT}
    [DEBUG] Debug Mode: {settings.DEBUG}
    [DB] Database: {settings.DATABASE_PATH}
    """)
    
    uvicorn.run(
        app,
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.DEBUG
    )
