-- AI Corporate Communication Agent - SQLite Schema
-- Comprehensive database design for production-ready system

-- Users Table
CREATE TABLE IF NOT EXISTS users (
    id TEXT PRIMARY KEY,
    tenant_id TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    role TEXT DEFAULT 'client',  -- admin, employee, client
    department TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT 1,
    FOREIGN KEY (tenant_id) REFERENCES tenants(id)
);

-- Tenants Table (Multi-tenant support)
CREATE TABLE IF NOT EXISTS tenants (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    email_domain TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT 1,
    settings TEXT  -- JSON for tenant-specific settings
);

-- Chats Table (Real-time chat history)
CREATE TABLE IF NOT EXISTS chats (
    id TEXT PRIMARY KEY,
    tenant_id TEXT NOT NULL,
    user_id TEXT NOT NULL,
    ai_response TEXT,
    user_message TEXT NOT NULL,
    message_type TEXT DEFAULT 'text',  -- text, attachment, system
    intent TEXT,  -- refund, support, urgent, meeting, etc
    confidence REAL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_escalated BOOLEAN DEFAULT 0,
    escalation_reason TEXT,
    FOREIGN KEY (tenant_id) REFERENCES tenants(id),
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- Suggested Replies Table
CREATE TABLE IF NOT EXISTS suggested_replies (
    id TEXT PRIMARY KEY,
    chat_id TEXT NOT NULL,
    formal_reply TEXT NOT NULL,
    short_reply TEXT NOT NULL,
    friendly_reply TEXT NOT NULL,
    selected_reply TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (chat_id) REFERENCES chats(id)
);

-- Emails Table (Email automation)
CREATE TABLE IF NOT EXISTS emails (
    id TEXT PRIMARY KEY,
    email_id TEXT,
    tenant_id TEXT,
    from_user_id TEXT,
    from_employee_id TEXT,
    from_name TEXT,
    from_email TEXT,
    recipient TEXT,
    to_employee_id TEXT,
    to_name TEXT,
    to_email TEXT,
    subject TEXT NOT NULL,
    body TEXT NOT NULL,
    email_type TEXT DEFAULT 'draft',  -- draft, sent, scheduled, meeting, urgent, announcement, update
    status TEXT DEFAULT 'pending',  -- pending, sent, failed, bounced
    ai_generated BOOLEAN DEFAULT 0,
    is_manager_email BOOLEAN DEFAULT 0,
    sent_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    error_message TEXT,
    FOREIGN KEY (tenant_id) REFERENCES tenants(id),
    FOREIGN KEY (from_user_id) REFERENCES users(id)
);

-- Workflows Table (Trigger-based automation)
CREATE TABLE IF NOT EXISTS workflows (
    id TEXT PRIMARY KEY,
    tenant_id TEXT NOT NULL,
    name TEXT NOT NULL,
    trigger_type TEXT NOT NULL,  -- keyword, priority, user_action
    trigger_value TEXT NOT NULL,  -- e.g., "refund", "urgent"
    action_type TEXT NOT NULL,  -- escalate, email, notify, tag
    action_config TEXT,  -- JSON with action parameters
    enabled BOOLEAN DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (tenant_id) REFERENCES tenants(id)
);

-- Escalations Table (Escalated messages)
CREATE TABLE IF NOT EXISTS escalations (
    id TEXT PRIMARY KEY,
    tenant_id TEXT NOT NULL,
    chat_id TEXT NOT NULL,
    user_id TEXT NOT NULL,
    reason TEXT NOT NULL,
    priority TEXT DEFAULT 'medium',  -- low, medium, high, critical
    assigned_to TEXT,
    resolved BOOLEAN DEFAULT 0,
    resolved_by TEXT,
    resolved_at TIMESTAMP,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (tenant_id) REFERENCES tenants(id),
    FOREIGN KEY (chat_id) REFERENCES chats(id),
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (assigned_to) REFERENCES users(id),
    FOREIGN KEY (resolved_by) REFERENCES users(id)
);

-- Analytics Table (Metrics and logging)
CREATE TABLE IF NOT EXISTS analytics (
    id TEXT PRIMARY KEY,
    tenant_id TEXT NOT NULL,
    metric_type TEXT NOT NULL,  -- response_time, volume, satisfaction
    metric_value REAL NOT NULL,
    tags TEXT,  -- JSON array of tags
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (tenant_id) REFERENCES tenants(id)
);

-- AI Logs Table (All AI interactions logged)
CREATE TABLE IF NOT EXISTS ai_logs (
    id TEXT PRIMARY KEY,
    tenant_id TEXT NOT NULL,
    chat_id TEXT NOT NULL,
    prompt TEXT,
    response TEXT,
    model_used TEXT,
    tokens_used INTEGER,
    cost REAL,
    processing_time_ms INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (tenant_id) REFERENCES tenants(id),
    FOREIGN KEY (chat_id) REFERENCES chats(id)
);

-- Create indexes for performance
CREATE INDEX IF NOT EXISTS idx_chats_tenant_user ON chats(tenant_id, user_id);
CREATE INDEX IF NOT EXISTS idx_chats_timestamp ON chats(timestamp);
CREATE INDEX IF NOT EXISTS idx_escalations_tenant_status ON escalations(tenant_id, resolved);
CREATE INDEX IF NOT EXISTS idx_emails_tenant_status ON emails(tenant_id, status);
CREATE INDEX IF NOT EXISTS idx_users_tenant ON users(tenant_id);
CREATE INDEX IF NOT EXISTS idx_ai_logs_chat ON ai_logs(chat_id);
