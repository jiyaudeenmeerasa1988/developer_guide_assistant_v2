from __future__ import annotations

import requests

from frontend.config import APP_API_KEY, BACKEND_URL, REQUEST_TIMEOUT


def _headers() -> dict[str, str]:
    headers = {"Content-Type": "application/json"}
    if APP_API_KEY:
        headers["X-API-Key"] = APP_API_KEY
    return headers


def health() -> dict:
    response = requests.get(f"{BACKEND_URL}/health", timeout=10)
    response.raise_for_status()
    return response.json()


def ask(question: str, session_id: str) -> dict:
    response = requests.post(
        f"{BACKEND_URL}/query",
        headers=_headers(),
        json={"question": question, "session_id": session_id},
        timeout=REQUEST_TIMEOUT,
    )
    if response.status_code >= 400:
        try:
            detail = response.json().get("detail", "Request failed")
        except Exception:
            detail = "Request failed"
        raise RuntimeError(detail)
    return response.json()


def clear_session(session_id: str) -> None:
    response = requests.delete(
        f"{BACKEND_URL}/query/{session_id}",
        headers=_headers(),
        timeout=15,
    )
    response.raise_for_status()
