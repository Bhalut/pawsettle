"""
Cookie-based JWT authentication backend.

Reads the JWT from an HttpOnly ``access_token`` cookie, falling back to
the standard ``Authorization: Bearer <token>`` header so that
``force_authenticate`` in tests and any transitional clients still work.
"""

from __future__ import annotations

from rest_framework.request import Request
from rest_framework_simplejwt.authentication import JWTAuthentication

ACCESS_COOKIE = "access_token"


class CookieJWTAuthentication(JWTAuthentication):  # type: ignore[misc]
    """Read JWT from HttpOnly cookie, falling back to Authorization header."""

    def authenticate(self, request: Request):
        raw_token = request.COOKIES.get(ACCESS_COOKIE)
        if raw_token is not None:
            validated_token = self.get_validated_token(raw_token)  # type: ignore[arg-type]
            return self.get_user(validated_token), validated_token

        # Fall back to Authorization header (backward-compatible)
        return super().authenticate(request)
