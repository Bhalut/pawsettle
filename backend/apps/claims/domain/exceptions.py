from __future__ import annotations

from core.api.exception_handler import DomainError


class ClaimDomainError(DomainError):
    """Base exception for claim domain rule violations."""


class ClaimValidationError(ClaimDomainError):
    """Field-level validation failure in claim domain."""

    def __init__(self, field_errors: dict[str, list[str]]):
        self.field_errors = field_errors
        first_message = next(iter(field_errors.values()))[0]
        super().__init__(first_message, code="validation_error", details=field_errors)


class CoverageViolationError(ClaimDomainError):
    """Invoice date falls outside pet coverage period."""

    def __init__(self, message: str = "Invoice date must fall within the pet coverage period."):
        super().__init__(
            message,
            code="coverage_out_of_range",
            details={"invoice_date": [message]},
        )


class InvoiceValidationError(ClaimDomainError):
    """Invoice file fails format, type, or size validation."""

    def __init__(self, message: str, *, details: dict | None = None):
        super().__init__(message, code="invalid_invoice_file", details=details or {})


class ReviewNotesRequiredError(ClaimDomainError):
    """Review notes are required when rejecting a claim."""

    def __init__(self):
        super().__init__(
            "Review notes are required when rejecting a claim.",
            code="review_notes_required",
            details={"review_notes": ["Review notes are required when rejecting a claim."]},
        )
