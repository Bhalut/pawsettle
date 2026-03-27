from django.conf import settings
from django.db import models
from django.utils import timezone
from django_fsm import FSMField, transition


class Claim(models.Model):
    """
    Represents a pet insurance claim submitted by a customer.
    The lifecycle of a claim is managed via a Finite State Machine (FSM).
    """

    id: int

    class Status(models.TextChoices):
        SUBMITTED = "SUBMITTED", "Submitted"
        PROCESSING = "PROCESSING", "Processing"
        IN_REVIEW = "IN_REVIEW", "In Review"
        APPROVED = "APPROVED", "Approved"
        REJECTED = "REJECTED", "Rejected"

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="claims",
    )
    pet = models.ForeignKey(
        "pets.Pet",
        on_delete=models.CASCADE,
        related_name="claims",
    )

    # Invoice file and metadata
    invoice = models.FileField(upload_to="invoices/%Y/%m/%d/")
    invoice_sha256 = models.CharField(max_length=64, unique=True)
    invoice_original_name = models.CharField(max_length=255, default="")
    invoice_mime_type = models.CharField(max_length=100, default="")
    invoice_size_bytes = models.PositiveBigIntegerField(default=0)
    invoice_date = models.DateField()

    # Claim details
    date_of_event = models.DateField()
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = FSMField(default=Status.SUBMITTED, choices=Status.choices)

    # Review information
    review_notes = models.TextField(blank=True, default="")
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviewed_claims",
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)

    # Processing timestamps
    processing_started_at = models.DateTimeField(null=True, blank=True)
    processing_completed_at = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    idempotency_key = models.UUIDField(null=True, blank=True, unique=True)

    class Meta:
        indexes = [
            models.Index(fields=["owner", "created_at"]),
            models.Index(fields=["owner", "status", "created_at"]),
            models.Index(fields=["pet", "created_at"]),
            models.Index(fields=["status", "created_at"]),
            models.Index(fields=["idempotency_key"]),
        ]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(amount__gt=0),
                name="claim_amount_gt_zero",
            ),
        ]
        ordering = ["-created_at"]

    @transition(field=status, source=Status.SUBMITTED, target=Status.PROCESSING)
    def start_processing(self):
        """Initial state transition when background processing begins."""
        self.processing_started_at = timezone.now()

    @transition(field=status, source=Status.PROCESSING, target=Status.IN_REVIEW)
    def move_to_review(self):
        """Transition to review state after basic validation passes."""
        self.processing_completed_at = timezone.now()

    @transition(field=status, source=Status.PROCESSING, target=Status.REJECTED)
    def auto_reject(self, reason=None):
        """Automatic rejection during background processing (e.g., policy mismatch)."""
        if reason:
            self.review_notes = reason
        self.processing_completed_at = timezone.now()

    @transition(field=status, source=Status.IN_REVIEW, target=Status.REJECTED)
    def reject_by_support(self, reason=None, reviewer=None):
        """Manual rejection by a support agent with justification."""
        if reason:
            self.review_notes = reason
        if reviewer is not None:
            self.reviewed_by = reviewer
            self.reviewed_at = timezone.now()
        self.processing_completed_at = timezone.now()

    @transition(field=status, source=Status.IN_REVIEW, target=Status.APPROVED)
    def approve(self, notes=None, reviewer=None):
        """Manual approval by a support agent."""
        if notes:
            self.review_notes = notes
        if reviewer is not None:
            self.reviewed_by = reviewer
            self.reviewed_at = timezone.now()
        self.processing_completed_at = timezone.now()

    def __str__(self):
        return f"Claim {self.id} - {self.pet.name} ({self.status})"
