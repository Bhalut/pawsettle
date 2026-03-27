"""
Cookie-based JWT authentication for Pawsettle.

Provides:
- ``CookieJWTAuthentication`` - DRF authentication class that reads JWT from HttpOnly cookies.
- ``CookieTokenObtainPairView`` - sets ``access_token`` and ``refresh_token`` as HttpOnly cookies.
- ``CookieTokenRefreshView`` - reads refresh from cookie, rotates both tokens.
- ``LogoutView`` - clears auth cookies.

Security:
- Access + refresh tokens are ``HttpOnly`` (immune to XSS).
- ``Secure`` flag is set when ``settings.DEBUG`` is ``False``.
- ``SameSite=Lax`` prevents CSRF for cross-origin requests.
- A readable ``csrftoken`` cookie is set for the double-submit pattern.
"""

from __future__ import annotations

from django.conf import settings
from django.middleware.csrf import get_token
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import InvalidToken, TokenError
from rest_framework_simplejwt.serializers import (
    TokenObtainPairSerializer,
    TokenRefreshSerializer,
)
from rest_framework_simplejwt.tokens import RefreshToken

from .cookie_auth_backend import ACCESS_COOKIE

# ── Cookie config ───────────────────────────────────────────────

REFRESH_COOKIE = "refresh_token"
ACCESS_MAX_AGE = int(settings.SIMPLE_JWT["ACCESS_TOKEN_LIFETIME"].total_seconds())
REFRESH_MAX_AGE = int(settings.SIMPLE_JWT["REFRESH_TOKEN_LIFETIME"].total_seconds())
COOKIE_SECURE = not settings.DEBUG
COOKIE_SAMESITE = "Lax"
COOKIE_PATH = "/"
REFRESH_COOKIE_PATH = "/api/auth/"  # restrict refresh cookie to auth endpoints


# ── Helpers ─────────────────────────────────────────────────────


def _set_auth_cookies(response: Response, access: str, refresh: str) -> None:
    """Set HttpOnly access and refresh cookies on a response."""
    response.set_cookie(
        ACCESS_COOKIE,
        access,
        max_age=ACCESS_MAX_AGE,
        httponly=True,
        secure=COOKIE_SECURE,
        samesite=COOKIE_SAMESITE,
        path=COOKIE_PATH,
    )
    response.set_cookie(
        REFRESH_COOKIE,
        refresh,
        max_age=REFRESH_MAX_AGE,
        httponly=True,
        secure=COOKIE_SECURE,
        samesite=COOKIE_SAMESITE,
        path=REFRESH_COOKIE_PATH,
    )


def _clear_auth_cookies(response: Response) -> None:
    """Remove auth cookies."""
    response.delete_cookie(ACCESS_COOKIE, path=COOKIE_PATH)
    response.delete_cookie(REFRESH_COOKIE, path=REFRESH_COOKIE_PATH)


# ── Views ───────────────────────────────────────────────────────


class CookieTokenObtainPairView(APIView):
    """
    POST /api/auth/login/

    Accepts ``{email, password}``, validates credentials, and sets
    ``access_token`` + ``refresh_token`` as HttpOnly cookies.

    Also sets a readable ``csrftoken`` cookie for the double-submit pattern.

    Response body contains user info (no tokens) to prevent localStorage storage.
    """

    permission_classes = [AllowAny]

    def post(self, request: Request) -> Response:
        serializer = TokenObtainPairSerializer(data=request.data)
        try:
            serializer.is_valid(raise_exception=True)
        except TokenError as e:
            raise InvalidToken(e.args[0]) from e

        access = serializer.validated_data["access"]
        refresh = serializer.validated_data["refresh"]

        response = Response({"detail": "Login successful."}, status=status.HTTP_200_OK)
        _set_auth_cookies(response, access, refresh)

        # Set a readable CSRF cookie for the double-submit pattern
        get_token(request)

        return response


class CookieTokenRefreshView(APIView):
    """
    POST /api/auth/refresh/

    Reads the ``refresh_token`` cookie, generates a new access token
    (and a new refresh token if rotation is enabled), and updates cookies.

    No tokens in request or response body.
    """

    permission_classes = [AllowAny]

    def post(self, request: Request) -> Response:
        raw_refresh = request.COOKIES.get(REFRESH_COOKIE)
        if not raw_refresh:
            return Response(
                {"detail": "Refresh token cookie not found."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        serializer = TokenRefreshSerializer(data={"refresh": raw_refresh})
        try:
            serializer.is_valid(raise_exception=True)
        except TokenError as e:
            raise InvalidToken(e.args[0]) from e

        access = serializer.validated_data["access"]
        # If ROTATE_REFRESH_TOKENS is True, we get a new refresh token
        refresh = serializer.validated_data.get("refresh", raw_refresh)

        response = Response({"detail": "Token refreshed."}, status=status.HTTP_200_OK)
        _set_auth_cookies(response, access, refresh)

        return response


class LogoutView(APIView):
    """
    POST /api/auth/logout/

    Clears auth cookies and optionally blacklists the refresh token.
    """

    permission_classes = [IsAuthenticated]

    def post(self, request: Request) -> Response:
        response = Response({"detail": "Logged out."}, status=status.HTTP_200_OK)
        _clear_auth_cookies(response)

        # Blacklist the refresh token if the blacklist app is installed
        raw_refresh = request.COOKIES.get(REFRESH_COOKIE)
        if raw_refresh:
            try:
                token = RefreshToken(raw_refresh)  # type: ignore[arg-type]
                token.blacklist()
            except (TokenError, AttributeError):
                pass  # blacklist app not installed, or token already expired/invalid

        return response
