"""Shared styles for Sharp Suite apps"""
import streamlit as st


def apply_dark_theme():
    """Apply the standard Sharp Suite dark theme"""
    st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Nunito:wght@400;600;700&display=swap');

/* Base */
*, *::before, *::after { font-family: 'Nunito', sans-serif !important; }
.stApp, [data-testid="stAppViewContainer"] { background: #0a0a0f !important; }
[data-testid="stHeader"] { background: transparent !important; }

/* Sidebar */
section[data-testid="stSidebar"] { background: #0d0d14 !important; border-right: 1px solid rgba(99,102,241,0.2); }
section[data-testid="stSidebar"] > div { background: #0d0d14 !important; }
section[data-testid="stSidebar"] * { color: #e5e5e5 !important; }
section[data-testid="stSidebar"] > div > div:first-child > div:first-child { display: none !important; }

/* Typography */
h1,h2,h3,h4,h5,h6 { color: #fff !important; }
p,span,label,div,li { color: #e5e5e5; }

/* Inputs */
.stTextInput > div > div > input, 
.stTextArea > div > div > textarea,
.stSelectbox > div > div,
[data-baseweb="select"] > div { 
    background: #12121a !important; 
    border: 1px solid rgba(99,102,241,0.3) !important; 
    color: #fff !important; 
    border-radius: 8px !important; 
}
[data-baseweb="tag"] { background: rgba(99,102,241,0.3) !important; color: white !important; }

/* Buttons */
.stButton > button { 
    background: linear-gradient(135deg, #6366f1, #8b5cf6) !important; 
    color: white !important; 
    border: none !important; 
    border-radius: 8px !important; 
    font-weight: 600 !important; 
}
.stDownloadButton > button { 
    background: #1a1a2e !important; 
    border: 1px solid rgba(99,102,241,0.3) !important; 
    color: white !important; 
}

/* File Uploader */
[data-testid="stFileUploader"] { 
    background: #12121a !important; 
    border: 1px dashed rgba(99,102,241,0.3) !important; 
    border-radius: 8px !important; 
}

/* Tabs */
.stTabs [data-baseweb="tab-list"] { background: transparent !important; gap: 8px; border-bottom: 1px solid rgba(99,102,241,0.2); }
.stTabs [data-baseweb="tab"] { background: transparent !important; color: #9ca3af !important; }
.stTabs [aria-selected="true"] { color: #fff !important; border-bottom: 2px solid #6366f1 !important; }

/* Radio buttons horizontal */
.stRadio > div { flex-direction: row !important; gap: 8px; flex-wrap: wrap; }
.stRadio > div > label { background: #12121a !important; padding: 10px 16px !important; border-radius: 8px !important; border: 1px solid rgba(99,102,241,0.2) !important; }

/* Popover */
div[data-testid="stPopover"] button { 
    background: linear-gradient(135deg, #6366f1, #8b5cf6) !important; 
    color: white !important; 
    border: none !important; 
    border-radius: 25px !important; 
}

/* Status Badge Animation */
@keyframes pulse { 0%, 100% { opacity: 1; } 50% { opacity: 0.7; } }
</style>""", unsafe_allow_html=True)


def render_header(title: str, subtitle: str, logo_url: str = "https://sharphuman.com/logo1-3.png"):
    """Render the standard app header"""
    st.markdown(f"""<div style="display:flex;align-items:center;gap:16px;padding:20px 0;border-bottom:1px solid rgba(99,102,241,0.2);margin-bottom:30px;">
        <img src="{logo_url}" style="width:50px;">
        <div>
            <h1 style="margin:0;font-size:28px;">{title}</h1>
            <p style="color:#9ca3af;margin:0;">{subtitle}</p>
        </div>
    </div>""", unsafe_allow_html=True)


def render_user_card(email: str, plan: str):
    """Render user info card for sidebar"""
    st.markdown(f"""<div style="background:rgba(99,102,241,0.1);border-radius:12px;padding:16px;margin-bottom:20px;">
        <p style="color:#9ca3af;margin:0;font-size:12px;">Logged in as</p>
        <p style="color:#fff;margin:4px 0;font-weight:600;">{email}</p>
        <p style="color:#6366f1;margin:0;font-size:12px;text-transform:uppercase;">{plan} plan</p>
    </div>""", unsafe_allow_html=True)


def render_status_badge(message: str):
    """Render the working status badge"""
    if message:
        st.markdown(f"""<div style="position:fixed;top:70px;right:20px;background:linear-gradient(135deg,#6366f1,#8b5cf6);color:white;padding:10px 20px;border-radius:25px;font-weight:600;z-index:999;animation:pulse 2s infinite;">
            {message}
        </div>""", unsafe_allow_html=True)


def render_active_nav_item(label: str):
    """Render an active navigation item (current app)"""
    st.markdown(f"""<div style="background:linear-gradient(135deg,#6366f1,#8b5cf6);padding:10px 16px;border-radius:8px;text-align:center;margin:4px 0;color:white;font-weight:600;">
        {label} ◀
    </div>""", unsafe_allow_html=True)


def render_input_card(content_func):
    """Render content inside a styled input card"""
    st.markdown('<div style="background:#12121a;border:1px solid rgba(99,102,241,0.2);border-radius:12px;padding:20px;margin:12px 0;">', unsafe_allow_html=True)
    content_func()
    st.markdown('</div>', unsafe_allow_html=True)


def render_success_box(content: str):
    """Render a success-styled box"""
    st.markdown(f"""<div style="background:rgba(16,185,129,0.1);border-left:3px solid #10b981;padding:12px 16px;margin:8px 0;border-radius:0 8px 8px 0;">
        {content}
    </div>""", unsafe_allow_html=True)


def render_warning_box(content: str):
    """Render a warning-styled box"""
    st.markdown(f"""<div style="background:rgba(234,179,8,0.1);border-left:3px solid #eab308;padding:12px 16px;margin:8px 0;border-radius:0 8px 8px 0;">
        {content}
    </div>""", unsafe_allow_html=True)


def render_error_box(content: str):
    """Render an error-styled box"""
    st.markdown(f"""<div style="background:rgba(239,68,68,0.1);border-left:3px solid #ef4444;padding:12px 16px;margin:8px 0;border-radius:0 8px 8px 0;">
        {content}
    </div>""", unsafe_allow_html=True)


def render_quote_box(content: str):
    """Render a quote/transcript styled box"""
    st.markdown(f"""<div style="background:#1a1a2e;border-left:3px solid #6366f1;padding:12px 16px;margin:8px 0;border-radius:0 8px 8px 0;font-style:italic;color:#a5b4fc;">
        "{content}"
    </div>""", unsafe_allow_html=True)


def render_score_badge(score: int, max_score: int = 100, size: str = "large"):
    """Render a colored score badge"""
    if max_score == 100:
        color = "#10b981" if score >= 75 else "#eab308" if score >= 50 else "#ef4444"
    else:  # Assume 10-point scale
        color = "#10b981" if score >= 8 else "#eab308" if score >= 6 else "#f97316" if score >= 4 else "#ef4444"
    
    if size == "large":
        return f'<span style="color:{color};font-size:48px;font-weight:bold;">{score}<span style="font-size:18px;color:#6b7280;">/{max_score}</span></span>'
    else:
        return f'<span style="background:rgba(99,102,241,0.2);color:{color};padding:6px 14px;border-radius:20px;font-size:13px;">{score}/{max_score}</span>'
