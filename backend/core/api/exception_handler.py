from __future__ import annotations

from django.db import IntegrityError
from rest_framework import status
from rest_framework.exceptions import (
    APIException,
    AuthenticationFailed,
    NotAuthenticated,
    NotFound,
    PermissionDenied,
    ValidationError,
)
from rest_framework.response import Response
from rest_framework.views import exception_handler as drf_exception_handler


class ConflictError(APIException):
    status_code = status.HTTP_409_CONFLICT
    default_detail = "The request could not be completed because of a conflict."
    default_code = "conflict"

    def __init__(
        self, detail: str | None = None, code: str | None = None, details: dict | None = None
    ):
        self.extra_details = details or {}
        super().__init__(detail=detail or self.default_detail, code=code or self.default_code)


class BadRequestError(APIException):
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = "The request could not be completed because some input was invalid."
    default_code = "bad_request"

    def __init__(
        self, detail: str | None = None, code: str | None = None, details: dict | None = None
    ):
        self.extra_details = details or {}
        super().__init__(detail=detail or self.default_detail, code=code or self.default_code)


def _extract_message(detail: object, fallback: str) -> str:
    if isinstance(detail, list) and detail:
        return str(detail[0])
    if isinstance(detail, dict):
        for value in detail.values():
            if isinstance(value, list) and value:
                return str(value[0])
            return str(value)
    if detail:
        return str(detail)
    return fallback


def _extract_details(detail: object) -> dict:
    if isinstance(detail, dict):
        return detail
    if isinstance(detail, list):
        return {"non_field_errors": detail}
    return {}


# Mapping of DRF exception classes to their structured response codes and messages.
_EXCEPTION_MAP: dict[type[APIException], tuple[str, str]] = {
    ValidationError: ("validation_error", "Validation failed."),
    NotAuthenticated: ("not_authenticated", "Authentication credentials were not provided."),
    AuthenticationFailed: ("authentication_failed", "Authentication failed."),
    PermissionDenied: (
        "permission_denied",
        "You do not have permission to perform this action.",
    ),
    NotFound: ("not_found", "The requested resource was not found."),
}


def _handle_custom_api_exception(
    exc: ConflictError | BadRequestError, detail: object, payload: dict
) -> None:
    """Special handling for ConflictError and BadRequestError to extract custom codes and details."""
    try:
        code = exc.get_codes()
        payload["code"] = code if isinstance(code, str) else getattr(exc, "default_code", "error")
    except (AttributeError, TypeError):
        payload["code"] = getattr(exc, "default_code", "error")

    payload["message"] = _extract_message(detail, getattr(exc, "detail", "The request failed."))
    payload["details"] = getattr(exc, "extra_details", {})


class DomainError(Exception):
    """Base class for domain-layer exceptions across all apps."""

    def __init__(self, message: str, code: str = "domain_error", details: dict | None = None):
        self.code = code
        self.details = details or {}
        super().__init__(message)


def _handle_domain_exception(exc: Exception) -> Response | None:
    """Translate domain-layer exceptions into structured HTTP responses."""
    if not isinstance(exc, DomainError):
        return None

    return Response(
        {
            "code": exc.code,
            "message": str(exc),
            "details": exc.details,
        },
        status=status.HTTP_400_BAD_REQUEST,
    )


def custom_exception_handler(exc: Exception, context: dict) -> Response | None:
    domain_response = _handle_domain_exception(exc)
    if domain_response is not None:
        return domain_response

    if isinstance(exc, IntegrityError):
        return Response(
            {
                "code": "integrity_error",
                "message": "The request could not be completed because it conflicts with existing data.",
                "details": {},
            },
            status=status.HTTP_409_CONFLICT,
        )

    response = drf_exception_handler(exc, context)

    if response is None:
        if isinstance(exc, (ConflictError, BadRequestError)):
            response = Response(status=exc.status_code)
        else:
            return None

    detail = getattr(response, "data", None)
    payload = {
        "code": getattr(exc, "default_code", "error"),
        "message": _extract_message(detail, "The request failed."),
        "details": _extract_details(detail),
    }

    # Apply mapping for common DRF exceptions
    for exc_class, (code, message) in _EXCEPTION_MAP.items():
        if isinstance(exc, exc_class):
            payload["code"] = code
            payload["message"] = message
            break
    else:
        # Special handling for our custom API exceptions if not handled by mapping
        if isinstance(exc, (ConflictError, BadRequestError)):
            _handle_custom_api_exception(exc, detail, payload)

    response.data = payload  # type: ignore[attr-defined]
    return response
