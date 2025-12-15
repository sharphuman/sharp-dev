"""Shared configuration for Sharp Suite apps"""
import os

# ===========================================
# SUPABASE
# ===========================================
SUPABASE_URL = "https://qkjtprqgblnfftrotyks.supabase.co"
SUPABASE_ANON_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InFranRwcnFnYmxuZmZ0cm90eWtzIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NjUzNTgzNDAsImV4cCI6MjA4MDkzNDM0MH0.pVzSq4M5i58zBGl7OPDhNL9qYBcg-bz8MVrBI5MQSkw"
SUPABASE_SERVICE_KEY = os.environ.get("SUPABASE_SERVICE_KEY", SUPABASE_ANON_KEY)

# ===========================================
# AUTH
# ===========================================
GOD_PASSWORD = os.environ.get("GOD_PASSWORD", "G0DHum@n101!!!")

# ===========================================
# API KEYS
# ===========================================
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "")
PERPLEXITY_API_KEY = os.environ.get("PERPLEXITY_API_KEY", "")

# ===========================================
# GHOST CMS (for Sharp Blog)
# ===========================================
GHOST_URL = os.environ.get("GHOST_URL", "")
GHOST_ADMIN_KEY = os.environ.get("GHOST_ADMIN_KEY", "")

# ===========================================
# APP URLS - Production
# ===========================================
APP_URLS = {
    "portal": "https://demo.sharphuman.com",
    "jd": "https://jd.sharphuman.com",
    "screen": "https://screen.sharphuman.com",
    "interview": "https://hire.sharphuman.com",
    "source": "https://outreach.sharphuman.com",
    "content": "https://content.sharphuman.com",
    "sales": "https://sales.sharphuman.com",
    "reach": "https://reach.sharphuman.com",
    "assistant": "https://assistant.sharphuman.com",
    "admin": "https://admin.sharphuman.com",
    "blog": "https://autoblogposter.sharphuman.com",
}

# ===========================================
# CLAUDE MODELS
# ===========================================
CLAUDE_SONNET = "claude-sonnet-4-20250514"
CLAUDE_OPUS = "claude-opus-4-20250514"
DEFAULT_MODEL = CLAUDE_SONNET

# ===========================================
# COMMON CONSTANTS
# ===========================================
SESSION_EXPIRY_HOURS = 24
MAX_TOKENS_DEFAULT = 4000
REQUEST_TIMEOUT = 180
