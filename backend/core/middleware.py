import logging
import uuid

from django.http import JsonResponse
from rest_framework import status

from core.request_context import reset_request_id, set_request_id

logger = logging.getLogger(__name__)


class RequestIdMiddleware:
    response_header_name = "X-Request-ID"
    request_meta_name = "HTTP_X_REQUEST_ID"

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request_id = request.META.get(self.request_meta_name) or str(uuid.uuid4())
        request.request_id = request_id
        token = set_request_id(request_id)
        try:
            response = self.get_response(request)
            response[self.response_header_name] = request_id
            return response
        finally:
            reset_request_id(token)


class GlobalExceptionMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        try:
            return self.get_response(request)
        except Exception:
            logger.exception(
                "unhandled_exception",
                extra={
                    "path": request.path,
                    "method": request.method,
                    "request_id": getattr(request, "request_id", "-"),
                    "user_id": request.user.id
                    if getattr(request, "user", None) and request.user.is_authenticated
                    else None,
                },
            )
            return JsonResponse(
                {
                    "code": "server_error",
                    "message": "A server error occurred. Please try again later.",
                    "details": {},
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


class RequestLoggingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        import time

        start = time.monotonic()
        response = self.get_response(request)
        duration_ms = (time.monotonic() - start) * 1000

        user_id = (
            request.user.id
            if getattr(request, "user", None) and request.user.is_authenticated
            else None
        )

        log_fn = logger.info
        if response.status_code >= 500:
            log_fn = logger.error
        elif response.status_code >= 400:
            log_fn = logger.warning

        log_fn(
            "http_request method=%s path=%s status=%s duration_ms=%.1f user_id=%s",
            request.method,
            request.path,
            response.status_code,
            duration_ms,
            user_id,
        )
        return response


class SecurityHeadersMiddleware:
    _swagger_paths = ("/api/docs/", "/api/schema/")

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        if request.path.startswith(self._swagger_paths):
            response["Content-Security-Policy"] = (
                "default-src 'self'; "
                "script-src 'self' https://cdn.jsdelivr.net 'unsafe-inline'; "
                "style-src 'self' https://cdn.jsdelivr.net 'unsafe-inline'; "
                "img-src 'self' https://cdn.jsdelivr.net data:; "
                "object-src 'none';"
            )
        else:
            response["Content-Security-Policy"] = (
                "default-src 'self'; script-src 'self'; object-src 'none';"
            )

        response["X-Content-Type-Options"] = "nosniff"
        response["X-Frame-Options"] = "DENY"
        response["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        response["Referrer-Policy"] = "strict-origin-when-cross-origin"

        return response
