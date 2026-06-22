"""
Configuration settings for AI Corporate Communication Agent
Loads environment variables from .env file
"""
import os
from typing import List

class Settings:
    # API Configuration
    APP_NAME: str = os.getenv("APP_NAME", "AI Corporate Communication Agent")
    DEBUG: bool = os.getenv("DEBUG", "False").lower() == "true"
    API_HOST: str = os.getenv("API_HOST", "0.0.0.0")
    API_PORT: int = int(os.getenv("API_PORT", "8000"))
    
    # OpenAI Configuration
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")
    OPENAI_TEMPERATURE: float = float(os.getenv("OPENAI_TEMPERATURE", "0.7"))
    
    # Email Configuration
    SMTP_SERVER: str = os.getenv("SMTP_SERVER", "smtp.gmail.com")
    SMTP_PORT: int = int(os.getenv("SMTP_PORT", "587"))
    SMTP_USERNAME: str = os.getenv("SMTP_USERNAME", "")
    SMTP_PASSWORD: str = os.getenv("SMTP_PASSWORD", "")
    SMTP_FROM_EMAIL: str = os.getenv("SMTP_FROM_EMAIL", "")
    SMTP_FROM_NAME: str = os.getenv("SMTP_FROM_NAME", "Corporate AI Agent")
    
    # Database Configuration
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./database/app.db")
    DATABASE_PATH: str = os.getenv("DATABASE_PATH", "./database/app.db")
    
    # JWT/Security
    SECRET_KEY: str = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
    ALGORITHM: str = os.getenv("ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "1440"))
    
    # Tenant Configuration
    DEFAULT_TENANT_ID: str = os.getenv("DEFAULT_TENANT_ID", "default-tenant")
    
    # AI Response Settings
    MAX_RESPONSE_LENGTH: int = int(os.getenv("MAX_RESPONSE_LENGTH", "1000"))
    MIN_CONFIDENCE_THRESHOLD: float = float(os.getenv("MIN_CONFIDENCE_THRESHOLD", "0.7"))
    
    # Workflow Settings
    ENABLE_AUTO_ESCALATION: bool = os.getenv("ENABLE_AUTO_ESCALATION", "True").lower() == "true"
    ESCALATION_KEYWORDS: List[str] = os.getenv("ESCALATION_KEYWORDS", "refund,urgent,critical,emergency,issue").split(",")

# Load settings
settings = Settings()


