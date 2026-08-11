from __future__ import annotations

import hmac

from fastapi import Header, HTTPException, Request, status

from backend.app.container import AppContainer


def get_container(request: Request) -> AppContainer:
    return request.app.state.container


def verify_api_key(request: Request, x_api_key: str | None = Header(default=None)) -> None:
    expected = request.app.state.container.settings.app_api_key
    if not expected:
        return
    if not x_api_key or not hmac.compare_digest(x_api_key, expected):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API key",
        )
