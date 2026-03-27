from __future__ import annotations

from datetime import date
from decimal import Decimal
from pathlib import Path

from apps.claims.domain.exceptions import (
    ClaimValidationError,
    CoverageViolationError,
    InvoiceValidationError,
)
from apps.pets.models import Pet
from apps.users.domain.roles import UserRole
from apps.users.models import User

ALLOWED_INVOICE_EXTENSIONS = {".pdf", ".jpg", ".jpeg", ".png"}
ALLOWED_INVOICE_MIME_TYPES = {"application/pdf", "image/jpeg", "image/png"}
MAX_INVOICE_SIZE_BYTES = 10 * 1024 * 1024


def ensure_positive_amount(amount: Decimal) -> None:
    if amount <= 0:
        raise ClaimValidationError({"amount": ["Amount must be greater than zero."]})


def ensure_date_sequence(*, invoice_date: date, date_of_event: date) -> None:
    errors: dict[str, list[str]] = {}
    if date_of_event > date.today():
        errors["date_of_event"] = ["Date of event cannot be in the future."]
    if invoice_date < date_of_event:
        errors["invoice_date"] = ["Invoice date cannot be before the date of event."]
    if errors:
        raise ClaimValidationError(errors)


def ensure_owner_can_submit_claim(*, actor: User, pet: Pet) -> None:
    if actor.role != UserRole.CUSTOMER:
        raise ClaimValidationError({"owner": ["Only customers can submit claims."]})
    if pet.owner_id != actor.id:
        raise ClaimValidationError({"pet": ["You do not own this pet."]})


def ensure_invoice_date_within_coverage(*, pet: Pet, invoice_date: date) -> None:
    if pet.is_covered(invoice_date):
        return
    raise CoverageViolationError()


def ensure_support_reviewer(actor: User) -> None:
    if actor.role not in UserRole.STAFF_ROLES:
        raise ClaimValidationError({"detail": ["Only support staff can review claims."]})


def validate_invoice_file(uploaded_file) -> None:
    extension = Path(uploaded_file.name).suffix.lower()
    mime_type = getattr(uploaded_file, "content_type", "")
    errors: dict[str, list[str]] = {}
    if extension not in ALLOWED_INVOICE_EXTENSIONS:
        errors["invoice"] = ["Only PDF, JPG, and PNG files are allowed."]
    if mime_type and mime_type not in ALLOWED_INVOICE_MIME_TYPES:
        errors["invoice"] = ["Unsupported invoice content type."]
    if uploaded_file.size > MAX_INVOICE_SIZE_BYTES:
        errors["invoice"] = ["Invoice file must be 10 MB or smaller."]
    if errors:
        first_message = next(iter(errors.values()))[0]
        raise InvoiceValidationError(first_message, details=errors)
