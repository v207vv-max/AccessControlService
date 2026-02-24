from __future__ import annotations

from dataclasses import dataclass

from django.contrib.auth import get_user_model
from django.db import transaction
from django.utils import timezone

from accounts.models import RevokedToken
from .passwords import verify_password
from .jwt import (
    TokenPair,
    create_pair,
    decode,
    extract_jti,
    token_exp_datetime,
    JWTError,
)

User = get_user_model()


class AuthError(Exception):

    pass


@dataclass(frozen=True)
class LoginResult:
    user: User
    tokens: TokenPair


def _normalize_email(email: str) -> str:
    if not email:
        return ""
    return email.strip().lower()


@transaction.atomic
def login(email: str, password: str) -> LoginResult:
    email = _normalize_email(email)
    if not email or not password:
        raise AuthError("Email and password are required")

    try:
        user = User.objects.get(email=email)
    except User.DoesNotExist as e:
        raise AuthError("Invalid email or password") from e

    if not user.is_active:
        raise AuthError("The user is not active")


    if not verify_password(password, user.password):
        raise AuthError("Invalid email or password")

    tokens = create_pair(user_id=user.id)
    return LoginResult(user=user, tokens=tokens)


@transaction.atomic
def logout(refresh_token: str) -> None:

    if not refresh_token:
        raise AuthError("Refresh token is required")

    try:
        payload = decode(refresh_token)
    except JWTError as e:
        raise AuthError(str(e)) from e

    if payload.get("type") != "refresh":
        raise AuthError("Not a refresh token")

    jti = extract_jti(refresh_token)
    expires_at = token_exp_datetime(refresh_token)

    RevokedToken.objects.get_or_create(
        jti=jti,
        defaults={
            "token_type": RevokedToken.TOKEN_REFRESH,
            "expires_at": expires_at,
            "revoked_at": timezone.now(),
        },
    )


@transaction.atomic
def soft_delete(user: User, refresh_token: str | None = None) -> None:

    if not user or not getattr(user, "id", None):
        raise AuthError("User is required")


    user.is_active = False
    user.save(update_fields=["is_active"])


    if refresh_token:
        logout(refresh_token)