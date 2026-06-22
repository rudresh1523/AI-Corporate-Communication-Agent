"""
Database module for SQLite operations
Handles connections, queries, and schema initialization
"""
import sqlite3
import json
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime
import uuid
import os

class Database:
    def __init__(self, db_path: str = "./database/app.db"):
        self.db_path = db_path
        self.connection = None
        self.init_db()
    
    def init_db(self):
        """Initialize database and create tables from schema"""
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        
        try:
            self.connection = sqlite3.connect(self.db_path)
            self.connection.row_factory = sqlite3.Row
            
            # Load and execute schema
            schema_path = Path(__file__).parent.parent / "database" / "schema.sql"
            
            if not schema_path.exists():
                # Try alternative path
                schema_path = Path("database") / "schema.sql"
            
            if schema_path.exists():
                with open(schema_path, 'r', encoding='utf-8') as f:
                    schema = f.read()
                    self.connection.executescript(schema)
                    self.connection.commit()
                    print(f"[OK] Database initialized: {self.db_path}")
            else:
                print(f"[WARN] Schema file not found: {schema_path}")
        except Exception as e:
            print(f"[ERROR] Database initialization error: {e}")
            raise
    
    def execute(self, query: str, params: tuple = ()) -> sqlite3.Cursor:
        """Execute a query"""
        try:
            cursor = self.connection.cursor()
            cursor.execute(query, params)
            self.connection.commit()
            return cursor
        except Exception as e:
            print(f"[ERROR] Query execution error: {e}")
            raise
    
    def fetch_one(self, query: str, params: tuple = ()) -> Optional[Dict]:
        """Fetch a single row"""
        cursor = self.execute(query, params)
        row = cursor.fetchone()
        return dict(row) if row else None
    
    def fetch_all(self, query: str, params: tuple = ()) -> List[Dict]:
        """Fetch all rows"""
        cursor = self.execute(query, params)
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    
    # User operations
    def create_user(self, id: str, tenant_id: str, email: str, name: str, 
                   role: str = "client", department: str = None) -> Dict:
        """Create a new user"""
        query = """
        INSERT INTO users (id, tenant_id, email, name, role, department)
        VALUES (?, ?, ?, ?, ?, ?)
        """
        self.execute(query, (id, tenant_id, email, name, role, department))
        return self.fetch_one("SELECT * FROM users WHERE id = ?", (id,))
    
    def get_user(self, user_id: str) -> Optional[Dict]:
        """Get user by ID"""
        return self.fetch_one("SELECT * FROM users WHERE id = ?", (user_id,))
    
    def get_users_by_tenant(self, tenant_id: str) -> List[Dict]:
        """Get all users for a tenant"""
        return self.fetch_all("SELECT * FROM users WHERE tenant_id = ?", (tenant_id,))
    
    # Chat operations
    def create_chat(self, id: str, tenant_id: str, user_id: str, user_message: str,
                   ai_response: str = None, intent: str = None, 
                   confidence: float = 0.0) -> Dict:
        """Create a new chat message"""
        query = """
        INSERT INTO chats (id, tenant_id, user_id, user_message, ai_response, intent, confidence)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """
        self.execute(query, (id, tenant_id, user_id, user_message, ai_response, intent, confidence))
        return self.fetch_one("SELECT * FROM chats WHERE id = ?", (id,))
    
    def get_chat(self, chat_id: str) -> Optional[Dict]:
        """Get chat by ID"""
        return self.fetch_one("SELECT * FROM chats WHERE id = ?", (chat_id,))
    
    def get_chat_history(self, user_id: str, tenant_id: str, limit: int = 50) -> List[Dict]:
        """Get chat history for a user"""
        query = """
        SELECT * FROM chats 
        WHERE user_id = ? AND tenant_id = ? 
        ORDER BY timestamp DESC 
        LIMIT ?
        """
        return self.fetch_all(query, (user_id, tenant_id, limit))
    
    def update_chat_response(self, chat_id: str, ai_response: str, intent: str = None, 
                            confidence: float = 0.0):
        """Update chat with AI response"""
        query = "UPDATE chats SET ai_response = ?, intent = ?, confidence = ? WHERE id = ?"
        self.execute(query, (ai_response, intent, confidence, chat_id))
    
    # Email operations
    def create_email(self, id: str, tenant_id: str, from_user_id: str, recipient: str,
                    subject: str, body: str, email_type: str = "draft",
                    ai_generated: bool = False) -> Dict:
        """Create an email"""
        query = """
        INSERT INTO emails (id, tenant_id, from_user_id, recipient, subject, body, email_type, ai_generated)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """
        self.execute(query, (id, tenant_id, from_user_id, recipient, subject, body, email_type, ai_generated))
        return self.fetch_one("SELECT * FROM emails WHERE id = ?", (id,))
    
    def get_email(self, email_id: str) -> Optional[Dict]:
        """Get email by ID"""
        return self.fetch_one("SELECT * FROM emails WHERE id = ?", (email_id,))
    
    def get_emails_by_tenant(self, tenant_id: str, status: str = None, limit: int = 50) -> List[Dict]:
        """Get emails for a tenant"""
        if status:
            query = "SELECT * FROM emails WHERE tenant_id = ? AND status = ? ORDER BY created_at DESC LIMIT ?"
            return self.fetch_all(query, (tenant_id, status, limit))
        else:
            query = "SELECT * FROM emails WHERE tenant_id = ? ORDER BY created_at DESC LIMIT ?"
            return self.fetch_all(query, (tenant_id, limit))
    
    def update_email_status(self, email_id: str, status: str, sent_at: str = None, error: str = None):
        """Update email status"""
        query = "UPDATE emails SET status = ?, sent_at = ?, error_message = ? WHERE id = ?"
        self.execute(query, (status, sent_at, error, email_id))
    
    # Escalation operations
    def create_escalation(self, id: str, tenant_id: str, chat_id: str, user_id: str,
                         reason: str, priority: str = "medium") -> Dict:
        """Create an escalation"""
        query = """
        INSERT INTO escalations (id, tenant_id, chat_id, user_id, reason, priority)
        VALUES (?, ?, ?, ?, ?, ?)
        """
        self.execute(query, (id, tenant_id, chat_id, user_id, reason, priority))
        return self.fetch_one("SELECT * FROM escalations WHERE id = ?", (id,))
    
    def get_escalations(self, tenant_id: str, resolved: bool = False, limit: int = 50) -> List[Dict]:
        """Get escalations for a tenant"""
        query = "SELECT * FROM escalations WHERE tenant_id = ? AND resolved = ? ORDER BY created_at DESC LIMIT ?"
        return self.fetch_all(query, (tenant_id, resolved, limit))
    
    def resolve_escalation(self, escalation_id: str, resolved_by: str, notes: str = None):
        """Resolve an escalation"""
        query = """
        UPDATE escalations 
        SET resolved = 1, resolved_by = ?, resolved_at = ?, notes = ? 
        WHERE id = ?
        """
        self.execute(query, (resolved_by, datetime.now().isoformat(), notes, escalation_id))
    
    # Analytics operations
    def log_ai_interaction(self, chat_id: str, tenant_id: str, prompt: str, response: str,
                          model: str, tokens: int, processing_time: int):
        """Log AI interaction"""
        id = str(uuid.uuid4())
        query = """
        INSERT INTO ai_logs (id, tenant_id, chat_id, prompt, response, model_used, tokens_used, processing_time_ms)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """
        self.execute(query, (id, tenant_id, chat_id, prompt, response, model, tokens, processing_time))
    
    def get_dashboard_stats(self, tenant_id: str) -> Dict:
        """Get dashboard statistics"""
        total_chats = self.fetch_one(
            "SELECT COUNT(*) as count FROM chats WHERE tenant_id = ?", (tenant_id,))['count']
        
        pending_escalations = self.fetch_one(
            "SELECT COUNT(*) as count FROM escalations WHERE tenant_id = ? AND resolved = 0", 
            (tenant_id,))['count']
        
        sent_emails = self.fetch_one(
            "SELECT COUNT(*) as count FROM emails WHERE tenant_id = ? AND status = 'sent'", 
            (tenant_id,))['count']
        
        active_users = self.fetch_one(
            "SELECT COUNT(*) as count FROM users WHERE tenant_id = ? AND is_active = 1", 
            (tenant_id,))['count']
        
        return {
            "total_chats": total_chats,
            "pending_escalations": pending_escalations,
            "sent_emails": sent_emails,
            "active_users": active_users,
            "timestamp": datetime.now().isoformat()
        }
    
    def close(self):
        """Close database connection"""
        if self.connection:
            self.connection.close()

# Global database instance
db = None

def get_db() -> Database:
    """Get or create database instance"""
    global db
    if db is None:
        db = Database()
    return db

    
    def execute(self, query: str, params: tuple = ()) -> sqlite3.Cursor:
        """Execute a query"""
        try:
            cursor = self.connection.cursor()
            cursor.execute(query, params)
            self.connection.commit()
            return cursor
        except Exception as e:
            print(f"❌ Query execution error: {e}")
            raise
    
    def fetch_one(self, query: str, params: tuple = ()) -> Optional[Dict]:
        """Fetch a single row"""
        cursor = self.execute(query, params)
        row = cursor.fetchone()
        return dict(row) if row else None
    
    def fetch_all(self, query: str, params: tuple = ()) -> List[Dict]:
        """Fetch all rows"""
        cursor = self.execute(query, params)
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    
    # User operations
    def create_user(self, id: str, tenant_id: str, email: str, name: str, 
                   role: str = "client", department: str = None) -> Dict:
        """Create a new user"""
        query = """
        INSERT INTO users (id, tenant_id, email, name, role, department)
        VALUES (?, ?, ?, ?, ?, ?)
        """
        self.execute(query, (id, tenant_id, email, name, role, department))
        return self.fetch_one("SELECT * FROM users WHERE id = ?", (id,))
    
    def get_user(self, user_id: str) -> Optional[Dict]:
        """Get user by ID"""
        return self.fetch_one("SELECT * FROM users WHERE id = ?", (user_id,))
    
    def get_users_by_tenant(self, tenant_id: str) -> List[Dict]:
        """Get all users for a tenant"""
        return self.fetch_all("SELECT * FROM users WHERE tenant_id = ?", (tenant_id,))
    
    # Chat operations
    def create_chat(self, id: str, tenant_id: str, user_id: str, user_message: str,
                   ai_response: str = None, intent: str = None, 
                   confidence: float = 0.0) -> Dict:
        """Create a new chat message"""
        query = """
        INSERT INTO chats (id, tenant_id, user_id, user_message, ai_response, intent, confidence)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """
        self.execute(query, (id, tenant_id, user_id, user_message, ai_response, intent, confidence))
        return self.fetch_one("SELECT * FROM chats WHERE id = ?", (id,))
    
    def get_chat(self, chat_id: str) -> Optional[Dict]:
        """Get chat by ID"""
        return self.fetch_one("SELECT * FROM chats WHERE id = ?", (chat_id,))
    
    def get_chat_history(self, user_id: str, tenant_id: str, limit: int = 50) -> List[Dict]:
        """Get chat history for a user"""
        query = """
        SELECT * FROM chats 
        WHERE user_id = ? AND tenant_id = ? 
        ORDER BY timestamp DESC 
        LIMIT ?
        """
        return self.fetch_all(query, (user_id, tenant_id, limit))
    
    def update_chat_response(self, chat_id: str, ai_response: str, intent: str = None, 
                            confidence: float = 0.0):
        """Update chat with AI response"""
        query = "UPDATE chats SET ai_response = ?, intent = ?, confidence = ? WHERE id = ?"
        self.execute(query, (ai_response, intent, confidence, chat_id))
    
    # Email operations
    def create_email(self, id: str, tenant_id: str, from_user_id: str, recipient: str,
                    subject: str, body: str, email_type: str = "draft",
                    ai_generated: bool = False) -> Dict:
        """Create an email"""
        query = """
        INSERT INTO emails (id, tenant_id, from_user_id, recipient, subject, body, email_type, ai_generated)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """
        self.execute(query, (id, tenant_id, from_user_id, recipient, subject, body, email_type, ai_generated))
        return self.fetch_one("SELECT * FROM emails WHERE id = ?", (id,))
    
    def get_email(self, email_id: str) -> Optional[Dict]:
        """Get email by ID"""
        return self.fetch_one("SELECT * FROM emails WHERE id = ?", (email_id,))
    
    def get_emails_by_tenant(self, tenant_id: str, status: str = None, limit: int = 50) -> List[Dict]:
        """Get emails for a tenant"""
        if status:
            query = "SELECT * FROM emails WHERE tenant_id = ? AND status = ? ORDER BY created_at DESC LIMIT ?"
            return self.fetch_all(query, (tenant_id, status, limit))
        else:
            query = "SELECT * FROM emails WHERE tenant_id = ? ORDER BY created_at DESC LIMIT ?"
            return self.fetch_all(query, (tenant_id, limit))
    
    def update_email_status(self, email_id: str, status: str, sent_at: str = None, error: str = None):
        """Update email status"""
        query = "UPDATE emails SET status = ?, sent_at = ?, error_message = ? WHERE id = ?"
        self.execute(query, (status, sent_at, error, email_id))
    
    # Escalation operations
    def create_escalation(self, id: str, tenant_id: str, chat_id: str, user_id: str,
                         reason: str, priority: str = "medium") -> Dict:
        """Create an escalation"""
        query = """
        INSERT INTO escalations (id, tenant_id, chat_id, user_id, reason, priority)
        VALUES (?, ?, ?, ?, ?, ?)
        """
        self.execute(query, (id, tenant_id, chat_id, user_id, reason, priority))
        return self.fetch_one("SELECT * FROM escalations WHERE id = ?", (id,))
    
    def get_escalations(self, tenant_id: str, resolved: bool = False, limit: int = 50) -> List[Dict]:
        """Get escalations for a tenant"""
        query = "SELECT * FROM escalations WHERE tenant_id = ? AND resolved = ? ORDER BY created_at DESC LIMIT ?"
        return self.fetch_all(query, (tenant_id, resolved, limit))
    
    def resolve_escalation(self, escalation_id: str, resolved_by: str, notes: str = None):
        """Resolve an escalation"""
        query = """
        UPDATE escalations 
        SET resolved = 1, resolved_by = ?, resolved_at = ?, notes = ? 
        WHERE id = ?
        """
        self.execute(query, (resolved_by, datetime.now().isoformat(), notes, escalation_id))
    
    # Analytics operations
    def log_ai_interaction(self, chat_id: str, tenant_id: str, prompt: str, response: str,
                          model: str, tokens: int, processing_time: int):
        """Log AI interaction"""
        id = str(uuid.uuid4())
        query = """
        INSERT INTO ai_logs (id, tenant_id, chat_id, prompt, response, model_used, tokens_used, processing_time_ms)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """
        self.execute(query, (id, tenant_id, chat_id, prompt, response, model, tokens, processing_time))
    
    def get_dashboard_stats(self, tenant_id: str) -> Dict:
        """Get dashboard statistics"""
        total_chats = self.fetch_one(
            "SELECT COUNT(*) as count FROM chats WHERE tenant_id = ?", (tenant_id,))['count']
        
        pending_escalations = self.fetch_one(
            "SELECT COUNT(*) as count FROM escalations WHERE tenant_id = ? AND resolved = 0", 
            (tenant_id,))['count']
        
        sent_emails = self.fetch_one(
            "SELECT COUNT(*) as count FROM emails WHERE tenant_id = ? AND status = 'sent'", 
            (tenant_id,))['count']
        
        active_users = self.fetch_one(
            "SELECT COUNT(*) as count FROM users WHERE tenant_id = ? AND is_active = 1", 
            (tenant_id,))['count']
        
        return {
            "total_chats": total_chats,
            "pending_escalations": pending_escalations,
            "sent_emails": sent_emails,
            "active_users": active_users,
            "timestamp": datetime.now().isoformat()
        }
    
    def close(self):
        """Close database connection"""
        if self.connection:
            self.connection.close()

# Global database instance
db = None

def get_db() -> Database:
    """Get or create database instance"""
    global db
    if db is None:
        db = Database()
    return db
