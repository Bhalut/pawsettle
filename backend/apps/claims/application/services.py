from __future__ import annotations

import logging

from django.db import transaction
from django.db.utils import IntegrityError
from django_fsm import TransitionNotAllowed

from apps.claims.application.selectors import visible_claims_for_user
from apps.claims.domain.exceptions import ReviewNotesRequiredError
from apps.claims.domain.policies import (
    ensure_date_sequence,
    ensure_invoice_date_within_coverage,
    ensure_owner_can_submit_claim,
    ensure_positive_amount,
    ensure_support_reviewer,
    validate_invoice_file,
)
from apps.claims.infrastructure.hashing import compute_file_sha256
from apps.claims.models import Claim
from apps.pets.models import Pet
from apps.users.models import User
from core.api.exception_handler import ConflictError

logger = logging.getLogger(__name__)


def submit_claim(
    *,
    actor: User,
    pet: Pet,
    invoice,
    invoice_date,
    date_of_event,
    amount,
    idempotency_key: str | None = None,
) -> Claim:
    if idempotency_key:
        existing = Claim.objects.filter(owner=actor, idempotency_key=idempotency_key).first()
        if existing:
            return existing

    ensure_owner_can_submit_claim(actor=actor, pet=pet)
    ensure_positive_amount(amount)
    ensure_date_sequence(invoice_date=invoice_date, date_of_event=date_of_event)
    ensure_invoice_date_within_coverage(pet=pet, invoice_date=invoice_date)
    validate_invoice_file(invoice)

    invoice_sha256 = compute_file_sha256(invoice)

    try:
        with transaction.atomic():
            if Claim.objects.filter(invoice_sha256=invoice_sha256).exists():
                raise ConflictError(
                    detail="This invoice has already been submitted.",
                    code="duplicate_invoice",
                    details={"invoice": ["An existing claim already uses this invoice."]},
                )

            claim = Claim.objects.create(
                owner=actor,
                pet=pet,
                idempotency_key=idempotency_key,
                invoice=invoice,
                invoice_sha256=invoice_sha256,
                invoice_original_name=invoice.name,
                invoice_mime_type=getattr(invoice, "content_type", ""),
                invoice_size_bytes=invoice.size,
                invoice_date=invoice_date,
                date_of_event=date_of_event,
                amount=amount,
            )
            claim.start_processing()
            claim.save(update_fields=["status", "processing_started_at", "updated_at"])

            from apps.claims.infrastructure.tasks import enqueue_claim_processing
            from core.request_context import get_request_id

            request_id = get_request_id()
            transaction.on_commit(lambda: enqueue_claim_processing(claim.id, request_id=request_id))
            logger.info(
                "claim_submitted claim_id=%s actor_id=%s pet_id=%s status=%s",
                claim.id,
                actor.id,
                pet.id,
                claim.status,
            )
    except IntegrityError as exc:
        raise ConflictError(
            detail="This invoice has already been submitted.",
            code="duplicate_invoice",
            details={"invoice": ["An existing claim already uses this invoice."]},
        ) from exc

    return claim


def process_claim(*, claim_id: int) -> Claim:
    with transaction.atomic():
        claim = Claim.objects.select_for_update().select_related("pet").get(id=claim_id)
        if claim.status != Claim.Status.PROCESSING:
            logger.info("claim_processing_skipped claim_id=%s status=%s", claim.id, claim.status)
            return claim

        if not claim.pet.is_covered(claim.invoice_date):
            claim.auto_reject(reason="Invoice date falls outside coverage.")
            claim.save(
                update_fields=["status", "review_notes", "processing_completed_at", "updated_at"]
            )
            logger.info(
                "claim_auto_rejected claim_id=%s pet_id=%s status=%s",
                claim.id,
                claim.pet_id,
                claim.status,
            )
            return claim

        claim.move_to_review()
        claim.save(update_fields=["status", "processing_completed_at", "updated_at"])
        logger.info(
            "claim_moved_to_review claim_id=%s pet_id=%s status=%s",
            claim.id,
            claim.pet_id,
            claim.status,
        )
        return claim


def approve_claim(*, actor: User, claim_id: int, review_notes: str = "") -> Claim:
    ensure_support_reviewer(actor)

    with transaction.atomic():
        claim = Claim.objects.select_for_update().get(id=claim_id)
        try:
            claim.approve(notes=review_notes, reviewer=actor)
        except TransitionNotAllowed as exc:
            raise ConflictError(
                detail="Only claims in review can be approved.",
                code="invalid_transition",
                details={"status": ["This claim cannot be approved from its current status."]},
            ) from exc
        claim.save(
            update_fields=[
                "status",
                "review_notes",
                "reviewed_by",
                "reviewed_at",
                "processing_completed_at",
                "updated_at",
            ]
        )
        logger.info(
            "claim_approved claim_id=%s reviewer_id=%s status=%s", claim.id, actor.id, claim.status
        )
        return claim


def reject_claim(*, actor: User, claim_id: int, review_notes: str) -> Claim:
    ensure_support_reviewer(actor)
    if not review_notes.strip():
        raise ReviewNotesRequiredError()

    with transaction.atomic():
        claim = Claim.objects.select_for_update().get(id=claim_id)
        try:
            claim.reject_by_support(reason=review_notes, reviewer=actor)
        except TransitionNotAllowed as exc:
            raise ConflictError(
                detail="Only claims in review can be rejected.",
                code="invalid_transition",
                details={"status": ["This claim cannot be rejected from its current status."]},
            ) from exc
        claim.save(
            update_fields=[
                "status",
                "review_notes",
                "reviewed_by",
                "reviewed_at",
                "processing_completed_at",
                "updated_at",
            ]
        )
        logger.info(
            "claim_rejected_by_support claim_id=%s reviewer_id=%s status=%s",
            claim.id,
            actor.id,
            claim.status,
        )
        return claim


def visible_claim_queryset(user: User):
    return visible_claims_for_user(user)
