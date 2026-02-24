from __future__ import annotations

from typing import Optional, Tuple

from django.contrib.auth import get_user_model
from rest_framework.authentication import BaseAuthentication, get_authorization_header
from rest_framework.exceptions import AuthenticationFailed

from accounts.models import RevokedToken
from accounts.services.jwt import decode, JWTError

User = get_user_model()


class JWTAuthentication(BaseAuthentication):

    keyword = "Bearer"

    def authenticate(self, request) -> Optional[Tuple[User, str]]:
        token = self._get_bearer_token(request)
        if token is None:
            return None
        try:
            payload = decode(token)
        except JWTError as e:
            raise AuthenticationFailed(str(e))

        token_type = payload.get("type")
        if token_type != "access":
            raise AuthenticationFailed("Invalid token type")

        jti = payload.get("jti")
        if not jti:
            raise AuthenticationFailed("Token has no jti")

        sub = payload.get("sub")
        if not sub:
            raise AuthenticationFailed("Token has no sub")


        if RevokedToken.objects.filter(jti=jti).exists():
            raise AuthenticationFailed("Token revoked")

        try:
            user = User.objects.get(id=int(sub))
        except (User.DoesNotExist, ValueError):
            raise AuthenticationFailed("User not found")

        if not user.is_active:
            raise AuthenticationFailed("User is inactive")

        return (user, token)

    def authenticate_header(self, request) -> str:
        return self.keyword

    def _get_bearer_token(self, request) -> Optional[str]:
        auth = get_authorization_header(request).decode("utf-8")

        if not auth:
            return None

        parts = auth.split()


        if len(parts) != 2:
            raise AuthenticationFailed("Invalid Authorization header format")

        if parts[0] != self.keyword:
            return None

        return parts[1]
