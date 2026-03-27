from __future__ import annotations

from datetime import date
from decimal import Decimal

from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management.base import BaseCommand
from django.db import transaction

from apps.claims.models import Claim
from apps.pets.models import Pet
from apps.users.models import User


class Command(BaseCommand):
    help = "Create deterministic demo users, pets, and claims for reviewer walkthroughs."

    customer_email = "customer.demo@pawsettle.test"
    support_email = "support.demo@pawsettle.test"
    admin_email = "admin.demo@pawsettle.test"
    demo_password = "DemoPass123!"

    def handle(self, *args, **options):
        with transaction.atomic():
            customer = self._upsert_user(
                email=self.customer_email,
                role=User.Role.CUSTOMER,
                first_name="Casey",
                last_name="Customer",
            )
            support = self._upsert_user(
                email=self.support_email,
                role=User.Role.SUPPORT,
                first_name="Sydney",
                last_name="Support",
            )
            self._upsert_user(
                email=self.admin_email,
                role=User.Role.ADMIN,
                first_name="Alex",
                last_name="Admin",
            )

            Claim.objects.filter(owner=customer).delete()
            Pet.objects.filter(owner=customer).delete()

            pet = Pet.objects.create(
                owner=customer,
                name="Milo",
                species=Pet.Species.CAT,
                birth_date=date(2022, 4, 10),
                coverage_start=date(2026, 3, 26),
            )

            self._create_processing_claim(customer=customer, pet=pet)
            self._create_in_review_claim(customer=customer, pet=pet)
            self._create_approved_claim(customer=customer, support=support, pet=pet)
            self._create_rejected_claim(customer=customer, support=support, pet=pet)

        self.stdout.write(self.style.SUCCESS("Demo data ready."))
        self.stdout.write("Customer: customer.demo@pawsettle.test / DemoPass123!")
        self.stdout.write("Support:  support.demo@pawsettle.test / DemoPass123!")
        self.stdout.write("Admin:    admin.demo@pawsettle.test / DemoPass123!")

    def _upsert_user(self, *, email: str, role: str, first_name: str, last_name: str) -> User:
        user, _ = User.objects.get_or_create(email=email, defaults={"role": role})
        user.role = role
        user.first_name = first_name
        user.last_name = last_name
        user.is_active = True
        user.set_password(self.demo_password)
        user.save()
        return user

    def _claim_kwargs(
        self, *, customer: User, pet: Pet, name: str, sha256: str, invoice_date: date
    ) -> dict:
        return {
            "owner": customer,
            "pet": pet,
            "invoice": SimpleUploadedFile(
                name, f"demo-{sha256}".encode(), content_type="application/pdf"
            ),
            "invoice_sha256": sha256,
            "invoice_original_name": name,
            "invoice_mime_type": "application/pdf",
            "invoice_size_bytes": 1024,
            "invoice_date": invoice_date,
            "date_of_event": invoice_date,
            "amount": Decimal("149.99"),
        }

    def _create_processing_claim(self, *, customer: User, pet: Pet) -> Claim:
        claim = Claim.objects.create(
            **self._claim_kwargs(
                customer=customer,
                pet=pet,
                name="processing-invoice.pdf",
                sha256="demo-processing-claim",
                invoice_date=date(2026, 3, 27),
            )
        )
        claim.start_processing()
        claim.save(update_fields=["status", "processing_started_at", "updated_at"])
        return claim

    def _create_in_review_claim(self, *, customer: User, pet: Pet) -> Claim:
        claim = Claim.objects.create(
            **self._claim_kwargs(
                customer=customer,
                pet=pet,
                name="in-review-invoice.pdf",
                sha256="demo-in-review-claim",
                invoice_date=date(2026, 4, 3),
            )
        )
        claim.start_processing()
        claim.move_to_review()
        claim.save(
            update_fields=[
                "status",
                "processing_started_at",
                "processing_completed_at",
                "updated_at",
            ]
        )
        return claim

    def _create_approved_claim(self, *, customer: User, support: User, pet: Pet) -> Claim:
        claim = Claim.objects.create(
            **self._claim_kwargs(
                customer=customer,
                pet=pet,
                name="approved-invoice.pdf",
                sha256="demo-approved-claim",
                invoice_date=date(2026, 4, 7),
            )
        )
        claim.start_processing()
        claim.move_to_review()
        claim.approve(notes="Approved for reimbursement.", reviewer=support)
        claim.save(
            update_fields=[
                "status",
                "review_notes",
                "reviewed_by",
                "reviewed_at",
                "processing_started_at",
                "processing_completed_at",
                "updated_at",
            ]
        )
        return claim

    def _create_rejected_claim(self, *, customer: User, support: User, pet: Pet) -> Claim:
        claim = Claim.objects.create(
            **self._claim_kwargs(
                customer=customer,
                pet=pet,
                name="rejected-invoice.pdf",
                sha256="demo-rejected-claim",
                invoice_date=date(2026, 4, 10),
            )
        )
        claim.start_processing()
        claim.move_to_review()
        claim.reject_by_support(
            reason="Support rejected the claim after manual review.",
            reviewer=support,
        )
        claim.save(
            update_fields=[
                "status",
                "review_notes",
                "reviewed_by",
                "reviewed_at",
                "processing_started_at",
                "processing_completed_at",
                "updated_at",
            ]
        )
        return claim
