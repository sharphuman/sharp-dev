"""Sharp Suite Common Module - Shared code across all Sharp apps"""

from .config import *
from .auth import (
    init_session_state,
    create_session,
    supabase_sign_in,
    supabase_sign_up,
    validate_session_token,
    check_url_auth,
    god_login,
    check_god_password,
    logout,
    get_user_email,
    get_user_id,
    build_app_url,
    log_usage,
    submit_feedback,
    require_god_only,
)
from .styles import (
    apply_dark_theme,
    render_header,
    render_user_card,
    render_status_badge,
    render_active_nav_item,
    render_input_card,
    render_success_box,
    render_warning_box,
    render_error_box,
    render_quote_box,
    render_score_badge,
)
from .utils import (
    call_claude,
    call_claude_with_history,
    call_perplexity,
    extract_text_from_file,
    parse_json_response,
    html_to_markdown,
    get_jd_history,
)

__version__ = "1.0.0"
