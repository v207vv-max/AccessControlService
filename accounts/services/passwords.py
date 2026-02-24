from __future__ import annotations

from django.contrib.auth.hashers import make_password, check_password


def hash_password(raw_password: str) -> str:
    if not raw_password or len(raw_password) < 8:
        raise ValueError("Password must be at least 8 characters")
    return make_password(raw_password)


def verify_password(raw_password: str, hashed_password: str) -> bool:
    if not raw_password or not hashed_password:
        return False
    return check_password(raw_password, hashed_password)