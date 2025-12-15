# Sharp Dev - Internal Development Environment

Internal/experimental tools for Sharp Suite. GOD-only access.

## 🏗️ Architecture

```
sharp-dev/
├── common/                    # Shared module (IDENTICAL to sharp-suite)
│   ├── __init__.py
│   ├── config.py             # Constants, API keys, URLs
│   ├── auth.py               # Authentication functions
│   ├── styles.py             # UI styling
│   └── utils.py              # Utilities (Claude API, file extraction, etc.)
│
├── apps/
│   ├── sharp_assistant/      # AI Recruiting Chat
│   │   ├── app.py
│   │   └── Dockerfile
│   │
│   └── sharp_blog/           # Blog Writer + Ghost Publisher
│       ├── app.py
│       └── Dockerfile
│
├── requirements.txt          # Shared dependencies (IDENTICAL to sharp-suite)
├── railway.json              # Railway deployment config
└── README.md
```

## 🚀 Deployment (Railway)

### Initial Setup

1. Create new Railway project: `sharp-dev`

2. Connect to this GitHub repo

3. Create services manually pointing to each app's Dockerfile:
   - **sharp-assistant**: `apps/sharp_assistant/Dockerfile`
   - **sharp-blog**: `apps/sharp_blog/Dockerfile`

4. Set shared environment variables at project level:
   ```
   ANTHROPIC_API_KEY=sk-ant-...
   SUPABASE_SERVICE_KEY=...
   GOD_PASSWORD=...
   PERPLEXITY_API_KEY=...        # For blog research
   GHOST_URL=https://your-ghost-site.com  # For blog publishing
   GHOST_ADMIN_KEY=...           # Ghost Admin API key
   ```

5. Add custom domains:
   - sharp-assistant: `assistant.sharphuman.com`
   - sharp-blog: `autoblogposter.sharphuman.com`

### Deploying Updates

Push to main branch → Railway auto-deploys

## 📦 Promoting App to Production

When an app is ready for production:

```bash
# 1. Copy app folder to sharp-suite
cp -r sharp-dev/apps/new_app sharp-suite/apps/

# 2. That's it! Works immediately because:
#    - Same common/ module
#    - Same requirements.txt
#    - Same environment variables
```

## 🔧 Adding New Apps

1. Create folder: `apps/new_app/`

2. Create `app.py` using common module:
   ```python
   import sys
   sys.path.insert(0, '/app')
   
   from common import (
       init_session_state, check_url_auth, god_login,
       apply_dark_theme, render_header, call_claude,
       # ... etc
   )
   
   def main():
       st.set_page_config(...)
       init_session_state()
       apply_dark_theme()
       # Your app logic
   
   if __name__ == "__main__":
       main()
   ```

3. Create `Dockerfile`:
   ```dockerfile
   FROM python:3.11-slim
   WORKDIR /app
   RUN apt-get update && apt-get install -y build-essential && rm -rf /var/lib/apt/lists/*
   COPY requirements.txt .
   RUN pip install --no-cache-dir -r requirements.txt
   COPY common/ ./common/
   COPY apps/new_app/app.py .
   EXPOSE 8501
   CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
   ```

4. Add service in Railway pointing to the new Dockerfile

## 🔑 Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `ANTHROPIC_API_KEY` | Yes | Claude API key |
| `SUPABASE_SERVICE_KEY` | Yes | Supabase service role key |
| `GOD_PASSWORD` | Yes | Admin access password |
| `OPENAI_API_KEY` | No | For audio transcription |
| `PERPLEXITY_API_KEY` | No | For AI research |
| `GHOST_URL` | No | Ghost CMS URL |
| `GHOST_ADMIN_KEY` | No | Ghost Admin API key |

## 📝 Common Module Reference

### Auth (`common.auth`)
- `init_session_state(extra_defaults)` - Initialize session
- `check_url_auth()` - Check URL token
- `god_login()` - Log in as GOD
- `check_god_password(pwd)` - Verify GOD password
- `require_god_only()` - Restrict to GOD users
- `logout()` - Clear session
- `get_user_email()` - Get current user email
- `build_app_url(app_name)` - Build URL with auth token
- `log_usage(app, action, tokens)` - Log to Supabase
- `submit_feedback(app, type, message)` - Submit feedback

### Styles (`common.styles`)
- `apply_dark_theme()` - Apply CSS
- `render_header(title, subtitle)` - App header
- `render_user_card(email, plan)` - Sidebar user info
- `render_status_badge(message)` - Working indicator
- `render_active_nav_item(label)` - Current nav item
- `render_success_box(content)` - Green box
- `render_warning_box(content)` - Yellow box
- `render_error_box(content)` - Red box

### Utils (`common.utils`)
- `call_claude(prompt, ...)` - Single Claude call
- `call_claude_with_history(messages, ...)` - Chat with history
- `call_perplexity(prompt, ...)` - Research API
- `extract_text_from_file(file)` - PDF/DOCX/etc extraction
- `parse_json_response(text)` - Parse JSON from Claude
- `html_to_markdown(html)` - Convert HTML to MD

## 🔒 Security

- All apps require GOD password
- No customer data stored
- Session tokens for cross-app navigation
- Usage logged to Supabase
