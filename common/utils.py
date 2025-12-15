"""Shared utility functions for Sharp Suite apps"""
import requests
import re
import io
import os
import json
import tempfile
import zipfile
from xml.etree import ElementTree
from .config import ANTHROPIC_API_KEY, OPENAI_API_KEY, PERPLEXITY_API_KEY, DEFAULT_MODEL, REQUEST_TIMEOUT
from .auth import log_usage


# ===========================================
# CLAUDE API
# ===========================================

def call_claude(prompt: str, max_tokens: int = 4000, model: str = None, 
                system_prompt: str = None, app: str = "unknown", action: str = "generate") -> tuple[str, int]:
    """
    Call Claude API and return response text and token count.
    
    Args:
        prompt: The user prompt
        max_tokens: Maximum tokens in response
        model: Model to use (defaults to config.DEFAULT_MODEL)
        system_prompt: Optional system prompt
        app: App name for logging
        action: Action name for logging
    
    Returns:
        Tuple of (response_text, estimated_tokens)
    """
    if not ANTHROPIC_API_KEY:
        return "Error: ANTHROPIC_API_KEY not set", 0
    
    model = model or DEFAULT_MODEL
    
    try:
        payload = {
            "model": model,
            "max_tokens": max_tokens,
            "messages": [{"role": "user", "content": prompt}]
        }
        if system_prompt:
            payload["system"] = system_prompt
        
        r = requests.post(
            "https://api.anthropic.com/v1/messages",
            headers={
                "x-api-key": ANTHROPIC_API_KEY,
                "Content-Type": "application/json",
                "anthropic-version": "2023-06-01"
            },
            json=payload,
            timeout=REQUEST_TIMEOUT
        )
        
        if r.status_code == 200:
            text = r.json()["content"][0]["text"]
            tokens = (len(prompt) + len(text)) // 4
            log_usage(app, action, tokens)
            return text, tokens
        return f"Error: {r.status_code} - {r.text}", 0
    except Exception as e:
        return f"Error: {str(e)}", 0


def call_claude_with_history(messages: list, max_tokens: int = 4000, model: str = None,
                             system_prompt: str = None, app: str = "unknown", action: str = "chat") -> tuple[str, int]:
    """
    Call Claude API with conversation history.
    
    Args:
        messages: List of {"role": "user"|"assistant", "content": "..."} dicts
        max_tokens: Maximum tokens in response
        model: Model to use
        system_prompt: Optional system prompt
        app: App name for logging
        action: Action name for logging
    
    Returns:
        Tuple of (response_text, estimated_tokens)
    """
    if not ANTHROPIC_API_KEY:
        return "Error: ANTHROPIC_API_KEY not set", 0
    
    model = model or DEFAULT_MODEL
    
    try:
        payload = {
            "model": model,
            "max_tokens": max_tokens,
            "messages": messages
        }
        if system_prompt:
            payload["system"] = system_prompt
        
        r = requests.post(
            "https://api.anthropic.com/v1/messages",
            headers={
                "x-api-key": ANTHROPIC_API_KEY,
                "Content-Type": "application/json",
                "anthropic-version": "2023-06-01"
            },
            json=payload,
            timeout=REQUEST_TIMEOUT
        )
        
        if r.status_code == 200:
            text = r.json()["content"][0]["text"]
            total_chars = sum(len(m["content"]) for m in messages) + len(text)
            tokens = total_chars // 4
            log_usage(app, action, tokens)
            return text, tokens
        return f"Error: {r.status_code} - {r.text}", 0
    except Exception as e:
        return f"Error: {str(e)}", 0


# ===========================================
# PERPLEXITY API
# ===========================================

def call_perplexity(prompt: str, app: str = "unknown", action: str = "research") -> str:
    """
    Call Perplexity API for research/web search.
    
    Returns:
        Response text or error message
    """
    if not PERPLEXITY_API_KEY:
        return "[Perplexity API key not configured - research unavailable]"
    
    try:
        r = requests.post(
            "https://api.perplexity.ai/chat/completions",
            headers={
                "Authorization": f"Bearer {PERPLEXITY_API_KEY}",
                "Content-Type": "application/json"
            },
            json={
                "model": "sonar-pro",
                "messages": [{"role": "user", "content": prompt}]
            },
            timeout=120
        )
        
        if r.status_code == 200:
            text = r.json()["choices"][0]["message"]["content"]
            log_usage(app, action, len(text) // 4)
            return text
        return f"[Perplexity error: {r.status_code}]"
    except Exception as e:
        return f"[Perplexity error: {str(e)}]"


# ===========================================
# FILE EXTRACTION
# ===========================================

def extract_text_from_file(uploaded_file) -> str:
    """
    Extract text from uploaded file with robust handling for PDF and DOCX.
    
    Supports: txt, pdf, docx, doc, vtt, srt, mp3, m4a, wav, mp4, webm
    
    Returns:
        Extracted text or error message starting with "["
    """
    if uploaded_file is None:
        return ""
    
    file_type = uploaded_file.name.split('.')[-1].lower()
    content = uploaded_file.read()
    uploaded_file.seek(0)
    
    # Plain text
    if file_type == 'txt':
        return content.decode('utf-8', errors='ignore')
    
    # PDF
    elif file_type == 'pdf':
        # Try PyMuPDF
        try:
            import fitz
            pdf = fitz.open(stream=content, filetype="pdf")
            text_parts = []
            for page in pdf:
                text_parts.append(page.get_text())
            pdf.close()
            result = "\n".join(text_parts)
            if result.strip():
                return result
        except Exception:
            pass
        
        # Fallback: basic extraction
        try:
            text = content.decode('latin-1', errors='ignore')
            matches = re.findall(r'\(([^)]+)\)', text)
            if matches:
                return ' '.join(matches)
        except Exception:
            pass
        
        return "[PDF extraction failed - please paste the content directly]"
    
    # DOCX
    elif file_type in ['docx', 'doc']:
        # Try python-docx
        try:
            from docx import Document
            doc = Document(io.BytesIO(content))
            paragraphs = []
            for p in doc.paragraphs:
                if p.text.strip():
                    paragraphs.append(p.text.strip())
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        if cell.text.strip():
                            paragraphs.append(cell.text.strip())
            if paragraphs:
                return '\n\n'.join(paragraphs)
        except Exception:
            pass
        
        # Fallback: raw XML from ZIP
        try:
            with zipfile.ZipFile(io.BytesIO(content)) as z:
                if 'word/document.xml' in z.namelist():
                    xml_content = z.read('word/document.xml')
                    tree = ElementTree.fromstring(xml_content)
                    texts = []
                    for elem in tree.iter():
                        if elem.text and elem.text.strip():
                            texts.append(elem.text.strip())
                    if texts:
                        return ' '.join(texts)
        except Exception:
            pass
        
        return "[DOCX extraction failed - please paste the content directly]"
    
    # Subtitles (VTT, SRT)
    elif file_type in ['vtt', 'srt']:
        text = content.decode('utf-8', errors='ignore')
        text = re.sub(r'\d{2}:\d{2}:\d{2}[.,]\d{3}\s*-->\s*\d{2}:\d{2}:\d{2}[.,]\d{3}', '', text)
        text = re.sub(r'WEBVTT.*?\n', '', text)
        text = re.sub(r'<[^>]+>', '', text)
        text = re.sub(r'^\d+$', '', text, flags=re.MULTILINE)
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        return '\n'.join(lines)
    
    # Audio/Video (requires OpenAI Whisper)
    elif file_type in ['mp3', 'm4a', 'wav', 'mp4', 'webm', 'ogg']:
        if not OPENAI_API_KEY:
            return "[Audio transcription requires OPENAI_API_KEY]"
        
        try:
            with tempfile.NamedTemporaryFile(suffix=f".{file_type}", delete=False) as tmp:
                tmp.write(content)
                tmp_path = tmp.name
            
            with open(tmp_path, 'rb') as f:
                r = requests.post(
                    "https://api.openai.com/v1/audio/transcriptions",
                    headers={"Authorization": f"Bearer {OPENAI_API_KEY}"},
                    files={"file": f},
                    data={"model": "whisper-1"},
                    timeout=300
                )
            
            os.unlink(tmp_path)
            
            if r.status_code == 200:
                return r.json().get("text", "")
            return f"[Transcription error: {r.status_code}]"
        except Exception as e:
            return f"[Transcription error: {str(e)}]"
    
    # Default: try as text
    return content.decode('utf-8', errors='ignore')


# ===========================================
# JSON PARSING
# ===========================================

def parse_json_response(text: str) -> dict | None:
    """
    Parse JSON from Claude response, handling markdown code blocks.
    
    Returns:
        Parsed dict or None if parsing fails
    """
    try:
        # Try to find JSON in code block
        match = re.search(r'```json\s*(.*?)\s*```', text, re.DOTALL)
        if match:
            return json.loads(match.group(1))
        
        # Try to find JSON in generic code block
        match = re.search(r'```\s*(.*?)\s*```', text, re.DOTALL)
        if match:
            return json.loads(match.group(1))
        
        # Try parsing entire text as JSON
        return json.loads(text)
    except Exception:
        return None


# ===========================================
# MARKDOWN/HTML CONVERSION
# ===========================================

def html_to_markdown(html: str) -> str:
    """Convert basic HTML to Markdown"""
    md = html
    md = re.sub(r'<h1[^>]*>(.*?)</h1>', r'# \1\n', md, flags=re.DOTALL)
    md = re.sub(r'<h2[^>]*>(.*?)</h2>', r'## \1\n', md, flags=re.DOTALL)
    md = re.sub(r'<h3[^>]*>(.*?)</h3>', r'### \1\n', md, flags=re.DOTALL)
    md = re.sub(r'<p[^>]*>(.*?)</p>', r'\1\n\n', md, flags=re.DOTALL)
    md = re.sub(r'<strong>(.*?)</strong>', r'**\1**', md, flags=re.DOTALL)
    md = re.sub(r'<b>(.*?)</b>', r'**\1**', md, flags=re.DOTALL)
    md = re.sub(r'<em>(.*?)</em>', r'*\1*', md, flags=re.DOTALL)
    md = re.sub(r'<i>(.*?)</i>', r'*\1*', md, flags=re.DOTALL)
    md = re.sub(r'<li>(.*?)</li>', r'- \1\n', md, flags=re.DOTALL)
    md = re.sub(r'<[^>]+>', '', md)  # Remove remaining tags
    md = re.sub(r'\n{3,}', '\n\n', md)  # Clean up extra newlines
    return md.strip()


# ===========================================
# DATA HELPERS
# ===========================================

def get_jd_history(user_id: str, limit: int = 20) -> list:
    """Fetch JD history from Supabase"""
    from .config import SUPABASE_URL, SUPABASE_ANON_KEY, SUPABASE_SERVICE_KEY
    
    if not user_id or user_id == "god":
        return []
    
    try:
        r = requests.get(
            f"{SUPABASE_URL}/rest/v1/jd_history?user_id=eq.{user_id}&order=created_at.desc&limit={limit}",
            headers={
                "apikey": SUPABASE_ANON_KEY,
                "Authorization": f"Bearer {SUPABASE_SERVICE_KEY}"
            },
            timeout=10
        )
        return r.json() if r.status_code == 200 else []
    except Exception:
        return []
