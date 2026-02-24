from __future__ import annotations

import uuid
from dataclasses import dataclass
from datetime import timedelta
from typing import Any

import jwt
from django.conf import settings
from django.utils import timezone


@dataclass(frozen=True)
class TokenPair:
    access: str
    refresh: str


class JWTError(Exception):
    pass


def _now() -> timezone.datetime:
    return timezone.now()


def _secret() -> str:
    secret = getattr(settings, "JWT_SECRET", None) or settings.SECRET_KEY
    if not secret:
        raise RuntimeError("JWT secret is not configured")
    return secret


def _algo() -> str:
    return getattr(settings, "JWT_ALGORITHM", "HS256")


def _access_ttl() -> timedelta:
    minutes = int(getattr(settings, "JWT_ACCESS_TTL_MINUTES", 15))
    return timedelta(minutes=minutes)


def _refresh_ttl() -> timedelta:
    days = int(getattr(settings, "JWT_REFRESH_TTL_DAYS", 7))
    return timedelta(days=days)


def encode(payload: dict[str, Any]) -> str:
    try:
        return jwt.encode(payload, _secret(), algorithm=_algo())
    except Exception as e:
        raise JWTError(f"Encode failed: {e}") from e


def decode(token: str) -> dict[str, Any]:
    try:
        return jwt.decode(token, _secret(), algorithms=[_algo()])
    except jwt.ExpiredSignatureError as e:
        raise JWTError("Token expired") from e
    except jwt.InvalidTokenError as e:
        raise JWTError("Invalid token") from e


def extract_jti(token: str) -> str:
    payload = decode(token)
    jti = payload.get("jti")
    if not jti:
        raise JWTError("Token has no jti")
    return str(jti)


def token_exp_datetime(token: str) -> timezone.datetime:
    payload = decode(token)
    exp = payload.get("exp")
    if not exp:
        raise JWTError("Token has no exp")
    return timezone.datetime.fromtimestamp(int(exp), tz=timezone.get_current_timezone())


def create_access(user_id: int) -> str:
    now = _now()
    exp = now + _access_ttl()
    payload = {
        "type": "access",
        "sub": str(user_id),
        "jti": uuid.uuid4().hex,
        "iat": int(now.timestamp()),
        "exp": int(exp.timestamp()),
    }
    return encode(payload)


def create_refresh(user_id: int) -> str:
    now = _now()
    exp = now + _refresh_ttl()
    payload = {
        "type": "refresh",
        "sub": str(user_id),
        "jti": uuid.uuid4().hex,
        "iat": int(now.timestamp()),
        "exp": int(exp.timestamp()),
    }
    return encode(payload)


def create_pair(user_id: int) -> TokenPair:
    return TokenPair(
        access=create_access(user_id),
        refresh=create_refresh(user_id),
    )