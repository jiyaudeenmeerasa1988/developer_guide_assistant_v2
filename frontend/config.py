from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env", override=False)

BACKEND_URL = os.getenv("BACKEND_URL", "http://127.0.0.1:8000").rstrip("/")
APP_API_KEY = os.getenv("APP_API_KEY", "")
REQUEST_TIMEOUT = float(os.getenv("FRONTEND_TIMEOUT_SECONDS", "90"))

APP_NAME = os.getenv("FRONTEND_APP_NAME", "Developer Documentation Assistant")
TAGLINE = os.getenv(
    "FRONTEND_TAGLINE",
    "Fast, grounded answers from your approved developer documentation.",
)
WELCOME_TITLE = os.getenv("FRONTEND_WELCOME_TITLE", "How can I help?")
WELCOME_TEXT = os.getenv(
    "FRONTEND_WELCOME_TEXT",
    "Ask about APIs, authentication, errors, rate limits, configuration, or troubleshooting.",
)
SHOW_REFERENCES = os.getenv("FRONTEND_SHOW_REFERENCES", "true").lower() in {
    "1", "true", "yes", "on"
}
SHOW_CONVERSATION_HISTORY = os.getenv(
    "FRONTEND_SHOW_CONVERSATION_HISTORY", "true"
).lower() in {"1", "true", "yes", "on"}
MAX_CONVERSATIONS = max(1, int(os.getenv("FRONTEND_MAX_CONVERSATIONS", "20")))
HISTORY_TITLE_LENGTH = max(16, int(os.getenv("FRONTEND_HISTORY_TITLE_LENGTH", "42")))
