from __future__ import annotations

import time
from typing import Any

import jwt

from app.core.settings import settings


def _base_claims() -> dict[str, Any]:
    now = int(time.time())
    return {
        "iss": settings.JWT_ISSUER,
        "aud": settings.JWT_AUDIENCE,
        "iat": now,
        "nbf": now,
    }


def create_access_token(subject: str) -> str:
    claims = _base_claims()
    claims.update(
        {
            "sub": subject,
            "typ": "access",
            "exp": claims["iat"] + settings.JWT_ACCESS_TTL_SECONDS,
        }
    )
    token = jwt.encode(claims, settings.JWT_SIGNING_KEY, algorithm="HS256")
    return token if isinstance(token, str) else token.decode()


def decode_token(token: str) -> dict[str, Any]:
    return jwt.decode(
        token,
        settings.JWT_SIGNING_KEY,
        algorithms=["HS256"],
        audience=settings.JWT_AUDIENCE,
        issuer=settings.JWT_ISSUER,
    )
