"""Sharp Blog - AI Blog Writer with Ghost Auto-Publishing (GOD-only)"""
import streamlit as st
import sys
import jwt
import time
from datetime import datetime
sys.path.insert(0, '/app')

from common import (
    # Auth
    init_session_state, check_url_auth, god_login, check_god_password,
    logout, get_user_email, build_app_url, submit_feedback, require_god_only,
    # Styles
    apply_dark_theme, render_header, render_user_card, render_status_badge, render_active_nav_item,
    # Utils
    call_claude, call_perplexity, html_to_markdown,
    # Config
    APP_URLS, GHOST_URL, GHOST_ADMIN_KEY,
)
import requests

APP_NAME = "blog"

# ===========================================
# GHOST CMS INTEGRATION
# ===========================================

def generate_ghost_token():
    """Generate JWT token for Ghost Admin API"""
    if not GHOST_ADMIN_KEY:
        return None
    
    try:
        key_id, secret = GHOST_ADMIN_KEY.split(':')
        iat = int(time.time())
        
        header = {'alg': 'HS256', 'typ': 'JWT', 'kid': key_id}
        payload = {
            'iat': iat,
            'exp': iat + 5 * 60,
            'aud': '/admin/'
        }
        
        token = jwt.encode(payload, bytes.fromhex(secret), algorithm='HS256', headers=header)
        return token
    except Exception as e:
        st.error(f"Token generation failed: {e}")
        return None


def publish_to_ghost(title: str, html_content: str, meta_description: str, tags: list, status: str = "draft"):
    """Publish post to Ghost CMS"""
    if not GHOST_URL or not GHOST_ADMIN_KEY:
        return {"success": False, "message": "Ghost not configured"}
    
    token = generate_ghost_token()
    if not token:
        return {"success": False, "message": "Failed to generate token"}
    
    try:
        # Format tags for Ghost
        ghost_tags = [{"name": tag.strip()} for tag in tags if tag.strip()]
        
        post_data = {
            "posts": [{
                "title": title,
                "html": html_content,
                "status": status,
                "meta_description": meta_description,
                "tags": ghost_tags,
            }]
        }
        
        r = requests.post(
            f"{GHOST_URL}/ghost/api/admin/posts/",
            headers={
                "Authorization": f"Ghost {token}",
                "Content-Type": "application/json"
            },
            json=post_data,
            timeout=30
        )
        
        if r.status_code == 201:
            post = r.json()["posts"][0]
            return {
                "success": True,
                "post_id": post["id"],
                "url": post.get("url", ""),
                "status": post["status"]
            }
        else:
            return {"success": False, "message": f"Ghost API error: {r.status_code} - {r.text}"}
    
    except Exception as e:
        return {"success": False, "message": str(e)}


# ===========================================
# CONTENT GENERATION
# ===========================================

def research_topic(topic: str) -> str:
    """Research topic using Perplexity"""
    prompt = f"""Research this topic thoroughly for a blog post: {topic}

Provide:
1. Key facts and statistics (with recent data)
2. Current trends and developments
3. Expert opinions and quotes (with attribution)
4. Common questions people have
5. Unique angles or perspectives

Focus on accuracy and cite sources where possible."""

    return call_perplexity(prompt, app=APP_NAME, action="research")


def generate_blog_post(topic: str, research: str, audience: str, tone: str, keywords: str, word_count: int) -> dict:
    """Generate blog post with Claude"""
    
    prompt = f"""Write a comprehensive blog post on: {topic}

## RESEARCH DATA
{research if research else "No research data provided - use your knowledge."}

## PARAMETERS
- Target Audience: {audience}
- Tone: {tone}
- SEO Keywords: {keywords}
- Target Word Count: {word_count}

## WRITING RULES
1. Write in natural, engaging language
2. Use H2 and H3 headers to structure content
3. Include practical, actionable insights
4. NO em-dashes (—), use commas or periods instead
5. NO clickbait or sensationalism
6. Include a compelling introduction and conclusion
7. Optimize for the provided SEO keywords naturally

Return your response as JSON:
```json
{{
    "title": "<SEO-optimized title>",
    "meta_title": "<60 char meta title>",
    "meta_description": "<155 char meta description>",
    "excerpt": "<2-3 sentence excerpt for previews>",
    "html_content": "<full HTML content with proper tags>",
    "tags": ["tag1", "tag2", "tag3"]
}}
```"""

    response, tokens = call_claude(prompt, max_tokens=6000, app=APP_NAME, action="generate_blog")
    
    # Parse JSON from response
    try:
        import re
        import json
        match = re.search(r'```json\s*(.*?)\s*```', response, re.DOTALL)
        if match:
            return json.loads(match.group(1))
        return json.loads(response)
    except:
        return {"error": "Failed to parse response", "raw": response}


def generate_social_posts(content: str, title: str) -> dict:
    """Generate social media versions of the blog post"""
    
    prompt = f"""Based on this blog post, create social media versions:

Title: {title}
Content: {content[:3000]}

Create:
1. LinkedIn post (150-200 words, professional)
2. Twitter/X thread (3-5 tweets, 280 chars each)
3. Facebook post (100-150 words, engaging)
4. Instagram caption (150-200 words, with emojis and hashtags)

Return as JSON:
```json
{{
    "linkedin": "<full post>",
    "twitter": ["<tweet 1>", "<tweet 2>", "<tweet 3>"],
    "facebook": "<full post>",
    "instagram": "<caption with hashtags>"
}}
```"""

    response, _ = call_claude(prompt, max_tokens=2000, app=APP_NAME, action="social_posts")
    
    try:
        import re
        import json
        match = re.search(r'```json\s*(.*?)\s*```', response, re.DOTALL)
        if match:
            return json.loads(match.group(1))
        return json.loads(response)
    except:
        return {"error": "Failed to parse", "raw": response}


# ===========================================
# UI COMPONENTS
# ===========================================

def render_sidebar():
    """Render sidebar navigation"""
    with st.sidebar:
        render_user_card(get_user_email(), "god")
        
        st.markdown("**Dev Tools**")
        render_active_nav_item("📝 Blog Writer")
        st.link_button("🤖 Assistant", build_app_url("assistant"), use_container_width=True)
        
        st.markdown("---")
        st.markdown("**Production Apps**")
        for key, label in [("jd", "📝 JD Writer"), ("screen", "🔍 Screener"), ("interview", "🎯 Interview")]:
            st.link_button(label, build_app_url(key), use_container_width=True)
        
        st.markdown("---")
        
        # Ghost status
        if GHOST_URL and GHOST_ADMIN_KEY:
            st.success("✅ Ghost Connected")
            st.caption(GHOST_URL)
        else:
            st.warning("⚠️ Ghost not configured")
            st.caption("Set GHOST_URL and GHOST_ADMIN_KEY")
        
        st.markdown("---")
        if st.button("🚪 Logout", use_container_width=True):
            logout()
            st.rerun()


def render_login():
    """Render GOD-only login"""
    c1, c2, c3 = st.columns([1, 1.2, 1])
    with c2:
        st.markdown("""<div style="text-align:center;padding:60px 0 30px;">
            <img src="https://sharphuman.com/logo1-3.png" style="width:80px;margin-bottom:20px;">
            <h1 style="margin:0;">Sharp Blog</h1>
            <p style="color:#9ca3af;">AI Blog Writer + Ghost Publisher</p>
            <p style="color:#f97316;font-size:12px;">🔒 Internal Tool - Admin Access Only</p>
        </div>""", unsafe_allow_html=True)
        
        pwd = st.text_input("Password", type="password", key="login_pwd")
        if st.button("Log In", use_container_width=True):
            if check_god_password(pwd):
                god_login()
                st.rerun()
            else:
                st.error("Invalid password")


def render_blog_form():
    """Render the blog creation form"""
    
    st.markdown("### 📝 Create Blog Post")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown('<div style="background:#12121a;border:1px solid rgba(99,102,241,0.2);border-radius:12px;padding:20px;margin:12px 0;">', unsafe_allow_html=True)
        st.markdown("**Topic & Keywords**")
        topic = st.text_input("Blog Topic", placeholder="e.g., The Future of AI in Recruitment")
        keywords = st.text_input("SEO Keywords", placeholder="e.g., AI recruitment, hiring automation, HR tech")
        context = st.text_area("Additional Context", height=100, placeholder="Any specific points to cover, data to include, or angle to take...")
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown('<div style="background:#12121a;border:1px solid rgba(99,102,241,0.2);border-radius:12px;padding:20px;margin:12px 0;">', unsafe_allow_html=True)
        st.markdown("**Style & Settings**")
        audience = st.selectbox("Target Audience", ["HR Professionals", "Business Leaders", "Technical", "General", "Recruiters", "Job Seekers"])
        tone = st.selectbox("Tone", ["Professional", "Conversational", "Thought Leadership", "Technical", "Casual"])
        word_count = st.slider("Target Word Count", 500, 2500, 1200, 100)
        use_research = st.checkbox("Use AI Research (Perplexity)", value=True)
        st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown("---")
    
    if st.button("🚀 Generate Blog Post", type="primary", use_container_width=True):
        if not topic:
            st.warning("Please enter a topic")
            return
        
        # Research phase
        research = ""
        if use_research:
            st.session_state.working_on = "Researching topic..."
            research = research_topic(topic)
            if context:
                research += f"\n\nAdditional context: {context}"
        elif context:
            research = context
        
        # Generation phase
        st.session_state.working_on = "Writing blog post..."
        result = generate_blog_post(topic, research, audience, tone, keywords, word_count)
        st.session_state.working_on = None
        
        if "error" not in result:
            st.session_state.blog_result = result
            st.session_state.research_data = research
            st.rerun()
        else:
            st.error(f"Generation failed: {result.get('error')}")
            if result.get('raw'):
                with st.expander("Raw response"):
                    st.text(result['raw'])


def render_blog_result():
    """Render the generated blog post"""
    
    result = st.session_state.blog_result
    
    if st.button("← Create New Post"):
        st.session_state.blog_result = None
        st.session_state.research_data = None
        st.rerun()
    
    st.markdown("---")
    
    # Preview tabs
    tab_preview, tab_html, tab_markdown, tab_social, tab_publish = st.tabs(["👁️ Preview", "💻 HTML", "📝 Markdown", "📱 Social", "🚀 Publish"])
    
    with tab_preview:
        st.markdown(f"## {result.get('title', 'Untitled')}")
        st.caption(f"Meta: {result.get('meta_description', '')}")
        st.markdown("---")
        st.markdown(result.get('html_content', ''), unsafe_allow_html=True)
        
        with st.expander("📊 SEO Details"):
            st.write(f"**Meta Title:** {result.get('meta_title', '')}")
            st.write(f"**Meta Description:** {result.get('meta_description', '')}")
            st.write(f"**Tags:** {', '.join(result.get('tags', []))}")
            st.write(f"**Excerpt:** {result.get('excerpt', '')}")
    
    with tab_html:
        st.code(result.get('html_content', ''), language='html')
        st.download_button("📥 Download HTML", result.get('html_content', ''), f"{result.get('title', 'blog')}.html", use_container_width=True)
    
    with tab_markdown:
        md_content = html_to_markdown(result.get('html_content', ''))
        md_full = f"# {result.get('title', '')}\n\n{md_content}"
        st.code(md_full, language='markdown')
        st.download_button("📥 Download Markdown", md_full, f"{result.get('title', 'blog')}.md", use_container_width=True)
    
    with tab_social:
        if st.button("🔄 Generate Social Posts", use_container_width=True):
            st.session_state.working_on = "Creating social versions..."
            social = generate_social_posts(result.get('html_content', ''), result.get('title', ''))
            st.session_state.working_on = None
            st.session_state.social_posts = social
            st.rerun()
        
        if st.session_state.get('social_posts'):
            social = st.session_state.social_posts
            
            if social.get('linkedin'):
                st.markdown("**LinkedIn**")
                st.text_area("", social['linkedin'], height=150, key="social_li")
            
            if social.get('twitter'):
                st.markdown("**Twitter/X Thread**")
                for i, tweet in enumerate(social['twitter'], 1):
                    st.text_area(f"Tweet {i}", tweet, height=80, key=f"tweet_{i}")
            
            if social.get('facebook'):
                st.markdown("**Facebook**")
                st.text_area("", social['facebook'], height=120, key="social_fb")
            
            if social.get('instagram'):
                st.markdown("**Instagram**")
                st.text_area("", social['instagram'], height=150, key="social_ig")
    
    with tab_publish:
        st.markdown("### 🚀 Publish to Ghost")
        
        if not GHOST_URL or not GHOST_ADMIN_KEY:
            st.warning("Ghost CMS is not configured. Set GHOST_URL and GHOST_ADMIN_KEY environment variables.")
        else:
            st.success(f"Connected to: {GHOST_URL}")
            
            publish_status = st.radio("Publish as:", ["draft", "published"], horizontal=True)
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("📤 Publish to Ghost", type="primary", use_container_width=True):
                    st.session_state.working_on = "Publishing to Ghost..."
                    
                    publish_result = publish_to_ghost(
                        title=result.get('title', ''),
                        html_content=result.get('html_content', ''),
                        meta_description=result.get('meta_description', ''),
                        tags=result.get('tags', []),
                        status=publish_status
                    )
                    
                    st.session_state.working_on = None
                    
                    if publish_result.get('success'):
                        st.success(f"✅ Published as {publish_result['status']}!")
                        if publish_result.get('url'):
                            st.markdown(f"[View Post]({publish_result['url']})")
                    else:
                        st.error(f"Failed: {publish_result.get('message')}")


def render_feedback():
    """Render feedback widget"""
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


# ===========================================
# MAIN APP
# ===========================================

def main():
    st.set_page_config(page_title="Sharp Blog", page_icon="📝", layout="wide")
    
    # Initialize
    init_session_state(extra_defaults={
        'blog_result': None,
        'research_data': None,
        'social_posts': None,
    })
    check_url_auth()
    apply_dark_theme()
    
    # Auth
    if not st.session_state.authenticated:
        render_login()
        st.stop()
    
    # GOD-only
    if not require_god_only():
        st.stop()
    
    # Status badge
    render_status_badge(st.session_state.working_on)
    
    # Sidebar
    render_sidebar()
    
    # Header
    render_header("Sharp Blog", "AI Blog Writer + Ghost Publisher")
    
    # Main content
    if st.session_state.blog_result:
        render_blog_result()
    else:
        render_blog_form()
    
    # Feedback
    render_feedback()


if __name__ == "__main__":
    main()
