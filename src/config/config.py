import config.environment as env
from pathlib import Path

API_URL = "http://127.0.0.1:11434/"
RAG_DOC_LIMIT = 10

HOME_PAGE_CSS = Path(env.CSS_DIR, "home_style.css")
CHAT_ASSISTANT_CSS = Path(env.CSS_DIR, "chat_assistant_style.css")
RAG_ASSISTANT_CSS = Path(env.CSS_DIR, "rag_assistant_style.css")
