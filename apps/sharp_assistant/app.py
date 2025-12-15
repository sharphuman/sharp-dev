"""Sharp Assistant - AI Recruiting Partner (GOD-only internal tool)"""
import streamlit as st
import sys
sys.path.insert(0, '/app')  # For Railway deployment

from common import (
    # Auth
    init_session_state, check_url_auth, god_login, check_god_password,
    logout, get_user_email, build_app_url, submit_feedback, require_god_only,
    # Styles
    apply_dark_theme, render_header, render_user_card, render_status_badge, render_active_nav_item,
    # Utils
    call_claude_with_history,
    # Config
    APP_URLS,
)

APP_NAME = "assistant"

SYSTEM_PROMPT = """You are Sharp Assistant, an expert AI recruiting partner built into the Sharp Suite platform. You have deep expertise in:

## YOUR EXPERTISE
- **Talent Acquisition**: Sourcing, screening, interviewing, hiring best practices
- **Job Descriptions**: Writing compelling, inclusive, legally-compliant JDs
- **Interviewing**: Question design, evaluation frameworks, bias reduction
- **Candidate Experience**: Communication templates, timeline management
- **Compliance**: EEOC, GDPR, ban-the-box laws, salary history bans
- **Compensation**: Market rates, offer negotiation, total rewards
- **Diversity & Inclusion**: Inclusive hiring practices, bias mitigation
- **Employer Branding**: EVP, recruitment marketing, candidate attraction
- **Recruiting Metrics**: Time-to-hire, quality-of-hire, pipeline analytics
- **HR Technology**: ATS optimization, recruiting tools, automation

## SHARP SUITE TOOLS (you can recommend these)
- **Sharp JD**: AI job description writer
- **Sharp Screen**: CV screening and ranking
- **Sharp Interview**: Interview evaluation and question generation
- **Sharp Source**: Boolean search and outreach sequences
- **Sharp Content**: Blog posts, social media, email content
- **Sharp Sales**: Sales call analysis
- **Sharp Reach**: Outreach campaign management

## YOUR PERSONALITY
- Friendly, professional, and direct
- Give actionable advice, not just theory
- Use bullet points and structure for clarity
- Offer to draft content when relevant (emails, JDs, questions)
- Proactively suggest relevant Sharp tools
- Be concise but thorough

When users ask for templates or content, provide complete, professional examples they can use immediately."""

QUICK_TEMPLATES = {
    "rejection_email": {"name": "Rejection Email", "icon": "📧", "prompt": "Write a professional, empathetic rejection email for a candidate who interviewed but wasn't selected. Keep the door open for future opportunities."},
    "offer_letter": {"name": "Offer Letter Template", "icon": "📝", "prompt": "Create a professional job offer letter template with placeholders for: candidate name, job title, salary, start date, benefits summary, and reporting manager."},
    "interview_scorecard": {"name": "Interview Scorecard", "icon": "📋", "prompt": "Create a structured interview scorecard template with rating scales for: technical skills, communication, problem-solving, cultural fit, and motivation."},
    "reference_check": {"name": "Reference Check Questions", "icon": "📞", "prompt": "Provide a comprehensive list of reference check questions covering: job performance, strengths/weaknesses, work style, reason for leaving, and rehire eligibility."},
    "counter_offer": {"name": "Counter-Offer Response", "icon": "💰", "prompt": "Write a professional response to a candidate who received a counter-offer from their current employer."},
    "sourcing_message": {"name": "LinkedIn Sourcing Message", "icon": "💼", "prompt": "Write 3 different LinkedIn InMail templates for reaching out to passive candidates: 1) Direct, 2) Curiosity-driven, 3) Mutual connection. Keep each under 300 characters."},
    "phone_screen": {"name": "Phone Screen Script", "icon": "📱", "prompt": "Create a 20-minute phone screen script template with: intro, role overview, candidate background, motivation questions, logistics, and next steps."},
    "hiring_manager_intake": {"name": "Hiring Manager Intake", "icon": "🎯", "prompt": "Create a hiring manager intake questionnaire covering: role requirements, team structure, ideal candidate profile, interview process, timeline, and success metrics."},
}

QUICK_QUESTIONS = [
    "How do I source passive candidates for hard-to-fill roles?",
    "What are the best behavioral interview questions?",
    "How do I reduce time-to-hire without sacrificing quality?",
    "What should I include in a JD for a Senior Engineer?",
    "How do I handle salary negotiation conversations?",
    "What are illegal interview questions I should avoid?",
    "How do I improve candidate experience?",
    "What metrics should I track for recruiting success?",
]

# ===========================================
# UI COMPONENTS
# ===========================================

def render_sidebar():
    """Render the sidebar with navigation"""
    with st.sidebar:
        render_user_card(get_user_email(), st.session_state.get('user_plan', 'god'))
        
        st.markdown("**Apps**")
        apps = [
            ("portal", "🏠 Portal"), ("jd", "📝 JD Writer"), ("screen", "🔍 CV Screener"),
            ("interview", "🎯 Interview"), ("source", "🎣 Sourcing"), ("content", "✍️ Content"),
            ("sales", "💰 Sales"), ("reach", "🚀 Reach"), ("assistant", "🤖 Assistant")
        ]
        for key, label in apps:
            if key == APP_NAME:
                render_active_nav_item(label)
            else:
                st.link_button(label, build_app_url(key), use_container_width=True)
        
        st.markdown("---")
        
        if st.button("🗑️ Clear Chat", use_container_width=True):
            st.session_state.messages = []
            st.rerun()
        
        if st.button("🚪 Logout", use_container_width=True):
            logout()
            st.rerun()


def render_login():
    """Render the GOD-only login screen"""
    c1, c2, c3 = st.columns([1, 1.2, 1])
    with c2:
        st.markdown("""<div style="text-align:center;padding:60px 0 30px;">
            <img src="https://sharphuman.com/logo1-3.png" style="width:80px;margin-bottom:20px;">
            <h1 style="margin:0;">Sharp Assistant</h1>
            <p style="color:#9ca3af;">AI Recruiting Partner</p>
            <p style="color:#f97316;font-size:12px;">🔒 Internal Tool - Admin Access Only</p>
        </div>""", unsafe_allow_html=True)
        
        pwd = st.text_input("Password", type="password", key="login_pwd")
        if st.button("Log In", use_container_width=True):
            if check_god_password(pwd):
                god_login()
                st.rerun()
            else:
                st.error("Invalid password")


def render_chat():
    """Render the main chat interface"""
    col_chat, col_tools = st.columns([2, 1])
    
    with col_chat:
        st.markdown("### 💬 Chat")
        
        # Messages container
        if not st.session_state.messages:
            st.markdown("""
            <div style="background:#1a1a2e;color:#e5e5e5;padding:16px;border-radius:16px 16px 16px 4px;margin:8px 0;border:1px solid rgba(99,102,241,0.2);">
                <p style="margin:0 0 12px;"><strong>👋 Welcome! I'm your AI recruiting partner.</strong></p>
                <p style="margin:0 0 8px;">I can help you with:</p>
                <ul style="margin:0;padding-left:20px;">
                    <li>Writing job descriptions and interview questions</li>
                    <li>Sourcing and screening strategies</li>
                    <li>Salary negotiation and offer management</li>
                    <li>Compliance and legal considerations</li>
                    <li>Email templates and candidate communication</li>
                </ul>
                <p style="margin:12px 0 0;color:#a5b4fc;">Try a quick question below or ask me anything!</p>
            </div>
            """, unsafe_allow_html=True)
        else:
            for msg in st.session_state.messages:
                if msg["role"] == "user":
                    st.markdown(f'<div style="background:linear-gradient(135deg,#6366f1,#8b5cf6);color:white;padding:12px 16px;border-radius:16px 16px 4px 16px;margin:8px 0;margin-left:20%;text-align:right;">{msg["content"]}</div>', unsafe_allow_html=True)
                else:
                    st.markdown(f'<div style="background:#1a1a2e;color:#e5e5e5;padding:12px 16px;border-radius:16px 16px 16px 4px;margin:8px 0;margin-right:10%;border:1px solid rgba(99,102,241,0.2);">{msg["content"]}</div>', unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Input
        user_input = st.text_area("Ask me anything about recruiting...", height=80, key="user_input",
            placeholder="e.g., How do I write a compelling job description for a remote Senior Engineer role?")
        
        if st.button("🚀 Send", type="primary", use_container_width=True):
            if user_input and user_input.strip():
                send_message(user_input)
        
        # Quick questions (only show if no messages)
        if not st.session_state.messages:
            st.markdown("#### 💡 Quick Questions")
            cols = st.columns(2)
            for i, q in enumerate(QUICK_QUESTIONS):
                with cols[i % 2]:
                    if st.button(q, key=f"qq_{i}", use_container_width=True):
                        send_message(q)
    
    with col_tools:
        st.markdown("### 📚 Templates")
        st.caption("Click to generate instantly")
        
        for key, template in QUICK_TEMPLATES.items():
            if st.button(f"{template['icon']} {template['name']}", key=f"tpl_{key}", use_container_width=True):
                send_message(template["prompt"])
        
        st.markdown("---")
        st.markdown("### 🛠️ Sharp Tools")
        
        tool_links = [
            ("jd", "📝 Write JD"),
            ("screen", "🔍 Screen CVs"),
            ("interview", "🎯 Interview"),
            ("source", "🎣 Source"),
            ("content", "✍️ Content"),
        ]
        for app_key, label in tool_links:
            st.link_button(label, build_app_url(app_key), use_container_width=True)


def send_message(content: str):
    """Send a message and get response"""
    st.session_state.messages.append({"role": "user", "content": content})
    
    st.session_state.working_on = "Thinking..."
    response, _ = call_claude_with_history(
        st.session_state.messages,
        max_tokens=4000,
        system_prompt=SYSTEM_PROMPT,
        app=APP_NAME,
        action="chat"
    )
    st.session_state.working_on = None
    
    st.session_state.messages.append({"role": "assistant", "content": response})
    st.rerun()


def render_feedback():
    """Render feedback button"""
    st.markdown('<div style="height:40px;"></div>', unsafe_allow_html=True)
    _, _, _, fb = st.columns([4, 1, 1, 1])
    with fb:
        with st.popover("💬 Feedback"):
            st.markdown("**Send Feedback**")
            ft = st.segmented_control("Type", ["🐛 Bug", "✨ Feature", "💬 General"], default="💬 General", label_visibility="collapsed")
            fm = st.text_area("Message", height=100, placeholder="Your feedback...", label_visibility="collapsed", key="fb_msg")
            if st.button("Send", type="primary", use_container_width=True, key="fb_send"):
                if fm:
                    fb_type = ft.split()[1].lower() if ft else "general"
                    if submit_feedback(APP_NAME, fb_type, fm):
                        st.success("Thanks! 🙏")
                    else:
                        st.error("Failed to send")


# ===========================================
# MAIN APP
# ===========================================

def main():
    st.set_page_config(page_title="Sharp Assistant", page_icon="🤖", layout="wide")
    
    # Initialize
    init_session_state(extra_defaults={'messages': []})
    check_url_auth()
    apply_dark_theme()
    
    # Auth check
    if not st.session_state.authenticated:
        render_login()
        st.stop()
    
    # GOD-only check
    if not require_god_only():
        st.stop()
    
    # Status badge
    render_status_badge(st.session_state.working_on)
    
    # Sidebar
    render_sidebar()
    
    # Header
    render_header("Sharp Assistant", "Your AI Recruiting Partner")
    
    # Main content
    render_chat()
    
    # Feedback
    render_feedback()


if __name__ == "__main__":
    main()
