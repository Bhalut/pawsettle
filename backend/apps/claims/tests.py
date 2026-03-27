from datetime import date
from decimal import Decimal
from io import StringIO
from types import SimpleNamespace
from typing import cast
from unittest.mock import patch

from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.db.utils import IntegrityError
from django.test import TestCase
from django_fsm import TransitionNotAllowed  # type: ignore[import-untyped]
from rest_framework import status
from rest_framework.response import Response
from rest_framework.test import APIClient, APITestCase

from apps.claims.application.services import (
    approve_claim,
    process_claim,
    reject_claim,
    submit_claim,
)
from apps.claims.domain.exceptions import (
    ClaimValidationError,
    CoverageViolationError,
    InvoiceValidationError,
)
from apps.claims.domain.policies import (
    MAX_INVOICE_SIZE_BYTES,
    ensure_invoice_date_within_coverage,
    ensure_support_reviewer,
    validate_invoice_file,
)
from apps.claims.models import Claim
from apps.pets.models import Pet
from apps.users.models import User
from core.api.exception_handler import ConflictError


class ClaimApiTests(APITestCase):
    client: APIClient

    def setUp(self):
        self.customer = User.objects.create_user(
            email="customer@example.com", password="StrongPassword123!"
        )
        self.support = User.objects.create_user(
            email="support@example.com",
            password="StrongPassword123!",
            role=User.Role.SUPPORT,
        )
        self.pet = Pet.objects.create(
            owner=self.customer,
            name="Milo",
            species=Pet.Species.CAT,
            birth_date=date(2022, 4, 10),
            coverage_start=date(2025, 3, 26),
        )

    def _invoice(self, content: bytes = b"invoice-bytes", name: str = "invoice.pdf"):
        return SimpleUploadedFile(name, content, content_type="application/pdf")

    @patch("apps.claims.infrastructure.tasks.process_claim_task.delay")
    def test_submit_claim_returns_processing_and_enqueues_background_work(self, delay_mock):
        self.client.force_authenticate(user=self.customer)

        with self.captureOnCommitCallbacks(execute=True):
            response = cast(
                Response,
                self.client.post(
                    "/api/claims/",
                    {
                        "pet": self.pet.id,
                        "invoice": self._invoice(),
                        "invoice_date": "2026-03-20",
                        "date_of_event": "2026-03-18",
                        "amount": "149.99",
                    },
                    format="multipart",
                ),
            )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        data = cast(dict, response.data)
        self.assertEqual(data["status"], Claim.Status.PROCESSING)
        claim = Claim.objects.get(id=data["id"])
        self.assertEqual(claim.owner, self.customer)
        self.assertTrue(claim.invoice_sha256)
        args, kwargs = delay_mock.call_args
        self.assertEqual(args[0], claim.id)
        self.assertIn("request_id", kwargs)

    @patch("apps.claims.infrastructure.tasks.process_claim_task.delay")
    def test_submit_claim_allows_invoice_on_coverage_start_boundary(self, delay_mock):
        self.client.force_authenticate(user=self.customer)

        with self.captureOnCommitCallbacks(execute=True):
            response = cast(
                Response,
                self.client.post(
                    "/api/claims/",
                    {
                        "pet": self.pet.id,
                        "invoice": self._invoice(name="coverage-start.pdf"),
                        "invoice_date": "2025-03-26",
                        "date_of_event": "2025-03-26",
                        "amount": "149.99",
                    },
                    format="multipart",
                ),
            )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        data = cast(dict, response.data)
        self.assertEqual(data["status"], Claim.Status.PROCESSING)
        delay_mock.assert_called_once()

    @patch("apps.claims.infrastructure.tasks.process_claim_task.delay")
    def test_submit_claim_allows_invoice_on_coverage_end_boundary(self, delay_mock):
        self.client.force_authenticate(user=self.customer)

        with self.captureOnCommitCallbacks(execute=True):
            response = cast(
                Response,
                self.client.post(
                    "/api/claims/",
                    {
                        "pet": self.pet.id,
                        "invoice": self._invoice(name="coverage-end.pdf"),
                        "invoice_date": "2026-03-25",
                        "date_of_event": "2026-03-24",
                        "amount": "149.99",
                    },
                    format="multipart",
                ),
            )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        data = cast(dict, response.data)
        self.assertEqual(data["status"], Claim.Status.PROCESSING)
        delay_mock.assert_called_once()

    def test_submit_claim_rejects_invoice_outside_coverage(self):
        self.client.force_authenticate(user=self.customer)

        response = cast(
            Response,
            self.client.post(
                "/api/claims/",
                {
                    "pet": self.pet.id,
                    "invoice": self._invoice(name="outside-coverage.pdf"),
                    "invoice_date": "2026-03-26",
                    "date_of_event": "2026-03-25",
                    "amount": "149.99",
                },
                format="multipart",
            ),
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        data = cast(dict, response.data)
        self.assertEqual(data["code"], "coverage_out_of_range")
        self.assertEqual(
            data["details"]["invoice_date"],
            ["Invoice date must fall within the pet coverage period."],
        )

    def test_duplicate_invoice_is_rejected(self):
        self.client.force_authenticate(user=self.customer)
        payload = {
            "pet": self.pet.id,
            "invoice_date": "2026-03-20",
            "date_of_event": "2026-03-18",
            "amount": "149.99",
        }

        first_response = cast(
            Response,
            self.client.post(
                "/api/claims/",
                {**payload, "invoice": self._invoice(content=b"same-file")},
                format="multipart",
            ),
        )
        self.assertEqual(first_response.status_code, status.HTTP_201_CREATED)

        second_response = cast(
            Response,
            self.client.post(
                "/api/claims/",
                {**payload, "invoice": self._invoice(content=b"same-file", name="renamed.pdf")},
                format="multipart",
            ),
        )

        self.assertEqual(second_response.status_code, status.HTTP_409_CONFLICT)
        data = cast(dict, second_response.data)
        self.assertEqual(data["code"], "duplicate_invoice")

    def test_idempotent_creation_returns_existing_claim(self):
        self.client.force_authenticate(user=self.customer)
        payload = {
            "pet": self.pet.id,
            "invoice_date": "2026-03-20",
            "date_of_event": "2026-03-18",
            "amount": "149.99",
        }
        idempotency_key = "12345678-1234-1234-1234-1234567890ab"

        first_response = cast(
            Response,
            self.client.post(
                "/api/claims/",
                {**payload, "invoice": self._invoice(content=b"file1")},
                format="multipart",
                HTTP_IDEMPOTENCY_KEY=idempotency_key,
            ),
        )
        self.assertEqual(first_response.status_code, status.HTTP_201_CREATED)
        first_id = first_response.data["id"]

        second_response = cast(
            Response,
            self.client.post(
                "/api/claims/",
                {**payload, "invoice": self._invoice(content=b"file1-retry")},
                format="multipart",
                HTTP_IDEMPOTENCY_KEY=idempotency_key,
            ),
        )
        self.assertEqual(second_response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(second_response.data["id"], first_id)
        self.assertEqual(Claim.objects.count(), 1)

    def test_invalid_status_query_param_returns_400(self):
        self.client.force_authenticate(user=self.customer)
        response = cast(Response, self.client.get("/api/claims/?status=INVALID_STATUS"))
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

        self.client.force_authenticate(user=self.support)
        response2 = cast(Response, self.client.get("/api/support/claims/?status=INVALID_STATUS"))
        self.assertEqual(response2.status_code, status.HTTP_400_BAD_REQUEST)

    def test_invalid_invoice_file_returns_structured_bad_request(self):
        self.client.force_authenticate(user=self.customer)

        response = cast(
            Response,
            self.client.post(
                "/api/claims/",
                {
                    "pet": self.pet.id,
                    "invoice": SimpleUploadedFile("invoice.txt", b"bad", content_type="text/plain"),
                    "invoice_date": "2026-03-20",
                    "date_of_event": "2026-03-18",
                    "amount": "149.99",
                },
                format="multipart",
            ),
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        data = cast(dict, response.data)
        self.assertEqual(data["code"], "invalid_invoice_file")
        self.assertIn("invoice", data["details"])

    def test_processing_claim_moves_to_review_when_invoice_is_covered(self):
        claim = Claim.objects.create(
            owner=self.customer,
            pet=self.pet,
            invoice=self._invoice(),
            invoice_sha256="abc123",
            invoice_original_name="invoice.pdf",
            invoice_mime_type="application/pdf",
            invoice_size_bytes=32,
            invoice_date=date(2026, 3, 20),
            date_of_event=date(2026, 3, 18),
            amount="149.99",
        )
        claim.start_processing()
        claim.save()

        process_claim(claim_id=claim.id)
        claim.refresh_from_db()

        self.assertEqual(claim.status, Claim.Status.IN_REVIEW)
        self.assertIsNotNone(claim.processing_completed_at)

    def test_processing_claim_auto_rejects_when_invoice_is_outside_coverage(self):
        claim = Claim.objects.create(
            owner=self.customer,
            pet=self.pet,
            invoice=self._invoice(),
            invoice_sha256="def456",
            invoice_original_name="invoice.pdf",
            invoice_mime_type="application/pdf",
            invoice_size_bytes=32,
            invoice_date=date(2026, 3, 26),
            date_of_event=date(2026, 3, 20),
            amount="149.99",
        )
        claim.start_processing()
        claim.save()

        process_claim(claim_id=claim.id)
        claim.refresh_from_db()

        self.assertEqual(claim.status, Claim.Status.REJECTED)
        self.assertEqual(claim.review_notes, "Invoice date falls outside coverage.")

    def test_processing_claim_is_idempotent_when_no_longer_processing(self):
        claim = Claim.objects.create(
            owner=self.customer,
            pet=self.pet,
            invoice=self._invoice(name="already-reviewed.pdf"),
            invoice_sha256="already-reviewed",
            invoice_original_name="already-reviewed.pdf",
            invoice_mime_type="application/pdf",
            invoice_size_bytes=32,
            invoice_date=date(2026, 3, 20),
            date_of_event=date(2026, 3, 18),
            amount="149.99",
            status=Claim.Status.IN_REVIEW,
        )

        process_claim(claim_id=claim.id)
        claim.refresh_from_db()

        self.assertEqual(claim.status, Claim.Status.IN_REVIEW)
        self.assertIsNone(claim.processing_completed_at)

    def test_support_can_approve_claim_in_review(self):
        claim = Claim.objects.create(
            owner=self.customer,
            pet=self.pet,
            invoice=self._invoice(),
            invoice_sha256="ghi789",
            invoice_original_name="invoice.pdf",
            invoice_mime_type="application/pdf",
            invoice_size_bytes=32,
            invoice_date=date(2026, 3, 20),
            date_of_event=date(2026, 3, 18),
            amount="149.99",
            status=Claim.Status.IN_REVIEW,
        )

        self.client.force_authenticate(user=self.support)
        response = cast(
            Response,
            self.client.post(
                f"/api/support/claims/{claim.id}/approve/",
                {"review_notes": "Looks good."},
                format="json",
            ),
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        claim.refresh_from_db()
        self.assertEqual(claim.status, Claim.Status.APPROVED)
        self.assertEqual(claim.reviewed_by, self.support)

    def test_customer_cannot_access_support_review_endpoints(self):
        claim = Claim.objects.create(
            owner=self.customer,
            pet=self.pet,
            invoice=self._invoice(),
            invoice_sha256="support-test",
            invoice_original_name="invoice.pdf",
            invoice_mime_type="application/pdf",
            invoice_size_bytes=32,
            invoice_date=date(2026, 3, 20),
            date_of_event=date(2026, 3, 18),
            amount="149.99",
            status=Claim.Status.IN_REVIEW,
        )

        self.client.force_authenticate(user=self.customer)
        response = cast(
            Response,
            self.client.post(
                f"/api/support/claims/{claim.id}/reject/",
                {"review_notes": "Nope"},
                format="json",
            ),
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_illegal_transition_returns_conflict(self):
        claim = Claim.objects.create(
            owner=self.customer,
            pet=self.pet,
            invoice=self._invoice(),
            invoice_sha256="illegal-transition",
            invoice_original_name="invoice.pdf",
            invoice_mime_type="application/pdf",
            invoice_size_bytes=32,
            invoice_date=date(2026, 3, 20),
            date_of_event=date(2026, 3, 18),
            amount="149.99",
            status=Claim.Status.PROCESSING,
        )

        self.client.force_authenticate(user=self.support)
        response = cast(
            Response,
            self.client.post(
                f"/api/support/claims/{claim.id}/approve/",
                {"review_notes": "Looks good."},
                format="json",
            ),
        )

        self.assertEqual(response.status_code, status.HTTP_409_CONFLICT)
        self.assertIsNotNone(
            response.data,
            f"Response data should not be None for 409 Conflict. Content: {response.content!r}",
        )
        data = cast(dict, response.data)
        self.assertEqual(data["code"], "invalid_transition")

    def test_support_reject_requires_claim_to_be_in_review(self):
        claim = Claim.objects.create(
            owner=self.customer,
            pet=self.pet,
            invoice=self._invoice(name="support-reject-processing.pdf"),
            invoice_sha256="support-reject-processing",
            invoice_original_name="support-reject-processing.pdf",
            invoice_mime_type="application/pdf",
            invoice_size_bytes=32,
            invoice_date=date(2026, 3, 20),
            date_of_event=date(2026, 3, 18),
            amount="149.99",
            status=Claim.Status.PROCESSING,
        )

        self.client.force_authenticate(user=self.support)
        response = cast(
            Response,
            self.client.post(
                f"/api/support/claims/{claim.id}/reject/",
                {"review_notes": "Needs more information."},
                format="json",
            ),
        )

        self.assertEqual(response.status_code, status.HTTP_409_CONFLICT)
        self.assertIsNotNone(
            response.data,
            f"Response data should not be None for 409 Conflict. Content: {response.content!r}",
        )
        data = cast(dict, response.data)
        self.assertEqual(data["code"], "invalid_transition")


class ClaimDomainAndServiceTests(TestCase):
    def setUp(self):
        self.customer = User.objects.create_user(
            email="customer@example.com", password="StrongPassword123!"
        )
        self.support = User.objects.create_user(
            email="support@example.com",
            password="StrongPassword123!",
            role=User.Role.SUPPORT,
        )
        self.pet = Pet.objects.create(
            owner=self.customer,
            name="Milo",
            species=Pet.Species.CAT,
            birth_date=date(2022, 4, 10),
            coverage_start=date(2025, 3, 26),
        )

    def _invoice(self, content: bytes = b"invoice-bytes", name: str = "invoice.pdf"):
        return SimpleUploadedFile(name, content, content_type="application/pdf")

    def _claim(self, *, status: str = Claim.Status.PROCESSING, invoice_date: date | None = None):
        claim = Claim.objects.create(
            owner=self.customer,
            pet=self.pet,
            invoice=self._invoice(name=f"{status.lower()}-invoice.pdf"),
            invoice_sha256=f"hash-{status.lower()}-{Claim.objects.count() + 1}",
            invoice_original_name="invoice.pdf",
            invoice_mime_type="application/pdf",
            invoice_size_bytes=32,
            invoice_date=invoice_date or date(2026, 3, 20),
            date_of_event=date(2026, 3, 18),
            amount="149.99",
            status=status,
        )
        return claim

    def test_coverage_policy_allows_start_and_end_boundaries(self):
        ensure_invoice_date_within_coverage(pet=self.pet, invoice_date=date(2025, 3, 26))
        ensure_invoice_date_within_coverage(pet=self.pet, invoice_date=date(2026, 3, 25))

    def test_coverage_policy_rejects_day_after_coverage_end(self):
        with self.assertRaises(CoverageViolationError) as context:
            ensure_invoice_date_within_coverage(pet=self.pet, invoice_date=date(2026, 3, 26))

        self.assertEqual(context.exception.code, "coverage_out_of_range")

    def test_invoice_file_policy_rejects_invalid_mime_type(self):
        with self.assertRaises(InvoiceValidationError) as context:
            validate_invoice_file(
                SimpleNamespace(
                    name="invoice.pdf", content_type="application/octet-stream", size=128
                )
            )

        self.assertEqual(context.exception.code, "invalid_invoice_file")

    def test_invoice_file_policy_rejects_oversized_file(self):
        with self.assertRaises(InvoiceValidationError) as context:
            validate_invoice_file(
                SimpleNamespace(
                    name="invoice.pdf",
                    content_type="application/pdf",
                    size=MAX_INVOICE_SIZE_BYTES + 1,
                )
            )

        self.assertEqual(context.exception.code, "invalid_invoice_file")

    def test_support_policy_rejects_customer_reviewer(self):
        with self.assertRaises(ClaimValidationError):
            ensure_support_reviewer(self.customer)

    def test_claim_fsm_allows_auto_reject_from_processing(self):
        claim = self._claim(status=Claim.Status.PROCESSING, invoice_date=date(2026, 3, 26))

        claim.auto_reject(reason="Invoice date falls outside coverage.")
        claim.save()
        claim.refresh_from_db()

        self.assertEqual(claim.status, Claim.Status.REJECTED)
        self.assertEqual(claim.review_notes, "Invoice date falls outside coverage.")

    def test_claim_fsm_reject_by_support_is_not_allowed_from_processing(self):
        claim = self._claim(status=Claim.Status.PROCESSING)

        with self.assertRaises(TransitionNotAllowed):
            claim.reject_by_support(reason="Needs review.", reviewer=self.support)

    def test_claim_fsm_approve_is_not_allowed_from_processing(self):
        claim = self._claim(status=Claim.Status.PROCESSING)

        with self.assertRaises(TransitionNotAllowed):
            claim.approve(notes="Looks good.", reviewer=self.support)

    def test_submit_claim_rejects_outside_coverage_before_persisting(self):
        with self.assertRaises(CoverageViolationError) as context:
            submit_claim(
                actor=self.customer,
                pet=self.pet,
                invoice=self._invoice(name="outside-coverage.pdf"),
                invoice_date=date(2026, 3, 26),
                date_of_event=date(2026, 3, 25),
                amount=Decimal("149.99"),
            )

        self.assertEqual(context.exception.code, "coverage_out_of_range")
        self.assertEqual(Claim.objects.count(), 0)

    @patch(
        "apps.claims.application.services.Claim.objects.create",
        side_effect=IntegrityError("duplicate"),
    )
    @patch("apps.claims.application.services.Claim.objects.filter")
    def test_submit_claim_maps_database_conflict_to_duplicate_invoice(
        self, filter_mock, _create_mock
    ):
        filter_mock.return_value.exists.return_value = False

        with self.assertRaises(ConflictError) as context:
            submit_claim(
                actor=self.customer,
                pet=self.pet,
                invoice=self._invoice(name="db-conflict.pdf"),
                invoice_date=date(2026, 3, 20),
                date_of_event=date(2026, 3, 18),
                amount=Decimal("149.99"),
            )

        self.assertEqual(context.exception.get_codes(), "duplicate_invoice")

    def test_approve_claim_service_requires_claim_to_be_in_review(self):
        claim = self._claim(status=Claim.Status.PROCESSING)

        with self.assertRaises(ConflictError) as context:
            approve_claim(actor=self.support, claim_id=claim.id, review_notes="Looks good.")

        self.assertEqual(context.exception.get_codes(), "invalid_transition")

    def test_reject_claim_service_requires_claim_to_be_in_review(self):
        claim = self._claim(status=Claim.Status.PROCESSING)

        with self.assertRaises(ConflictError) as context:
            reject_claim(
                actor=self.support, claim_id=claim.id, review_notes="Needs more information."
            )

        self.assertEqual(context.exception.get_codes(), "invalid_transition")


class SeedDemoCommandTests(TestCase):
    def test_seed_demo_creates_reviewable_users_pet_and_claims(self):
        stdout = StringIO()

        call_command("seed_demo", stdout=stdout)

        customer = User.objects.get(email="customer.demo@pawsettle.test")
        support = User.objects.get(email="support.demo@pawsettle.test")
        admin = User.objects.get(email="admin.demo@pawsettle.test")

        self.assertEqual(customer.role, User.Role.CUSTOMER)
        self.assertEqual(support.role, User.Role.SUPPORT)
        self.assertEqual(admin.role, User.Role.ADMIN)
        self.assertEqual(customer.pets.count(), 1)
        self.assertEqual(customer.claims.count(), 4)
        self.assertEqual(
            set(customer.claims.values_list("status", flat=True)),
            {
                Claim.Status.PROCESSING,
                Claim.Status.IN_REVIEW,
                Claim.Status.APPROVED,
                Claim.Status.REJECTED,
            },
        )
        self.assertIn("Demo data ready.", stdout.getvalue())


class ClaimOwnershipSecurityTests(APITestCase):
    """IDOR protection: customers must not access other customers' claims."""

    client: APIClient

    def setUp(self):
        self.customer_a = User.objects.create_user(
            email="alice@example.com", password="StrongPassword123!"
        )
        self.customer_b = User.objects.create_user(
            email="bob@example.com", password="StrongPassword123!"
        )
        self.support = User.objects.create_user(
            email="support@example.com",
            password="StrongPassword123!",
            role=User.Role.SUPPORT,
        )
        pet_b = Pet.objects.create(
            owner=self.customer_b,
            name="OtherPet",
            species=Pet.Species.DOG,
            birth_date=date(2022, 1, 1),
            coverage_start=date(2025, 3, 26),
        )
        self.claim_b = Claim.objects.create(
            owner=self.customer_b,
            pet=pet_b,
            invoice=SimpleUploadedFile("inv.pdf", b"data", content_type="application/pdf"),
            invoice_sha256="abc123deadbeef",
            invoice_original_name="inv.pdf",
            invoice_mime_type="application/pdf",
            invoice_size_bytes=4,
            invoice_date=date(2025, 6, 15),
            date_of_event=date(2025, 6, 10),
            amount="100.00",
        )

    def test_customer_a_cannot_see_customer_b_claim(self):
        self.client.force_authenticate(user=self.customer_a)
        response = self.client.get(f"/api/claims/{self.claim_b.id}/")
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_customer_a_cannot_list_customer_b_claims(self):
        self.client.force_authenticate(user=self.customer_a)
        response = self.client.get("/api/claims/")
        self.assertEqual(response.data["count"], 0)

    def test_customer_cannot_access_support_endpoints(self):
        self.client.force_authenticate(user=self.customer_a)
        response = self.client.get("/api/support/claims/")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_customer_cannot_approve_claims(self):
        self.client.force_authenticate(user=self.customer_a)
        response = self.client.post(f"/api/support/claims/{self.claim_b.id}/approve/")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_support_can_see_all_claims(self):
        self.client.force_authenticate(user=self.support)
        response = self.client.get("/api/support/claims/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)
