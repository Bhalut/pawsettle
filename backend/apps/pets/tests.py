from datetime import date, timedelta
from decimal import Decimal

from rest_framework import status
from rest_framework.test import APITestCase

from apps.claims.models import Claim
from apps.pets.domain.policies import COVERAGE_DAYS
from apps.pets.models import Pet
from apps.users.models import User


class PetApiTests(APITestCase):
    def setUp(self):
        self.customer = User.objects.create_user(
            email="customer@example.com", password="StrongPassword123!"
        )
        self.other_customer = User.objects.create_user(
            email="other@example.com", password="StrongPassword123!"
        )
        self.support = User.objects.create_user(
            email="support@example.com",
            password="StrongPassword123!",
            role=User.Role.SUPPORT,
        )
        self.today = date.today()
        self.valid_pet_data = {
            "name": "Milo",
            "species": "CAT",
            "birth_date": "2022-04-10",
            "coverage_start": self.today.isoformat(),
        }

    def test_customer_can_create_pet_and_coverage_end_is_derived(self):
        self.client.force_authenticate(user=self.customer)

        response = self.client.post("/api/pets/", self.valid_pet_data, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        expected_end = self.today + timedelta(days=COVERAGE_DAYS - 1)
        self.assertEqual(response.data["coverage_end"], expected_end.isoformat())
        self.assertEqual(Pet.objects.get().owner, self.customer)

    def test_customer_only_sees_own_pets(self):
        Pet.objects.create(
            owner=self.customer,
            name="Buddy",
            species=Pet.Species.DOG,
            birth_date=date(2022, 1, 1),
            coverage_start=self.today,
        )
        Pet.objects.create(
            owner=self.other_customer,
            name="Luna",
            species=Pet.Species.CAT,
            birth_date=date(2022, 2, 1),
            coverage_start=self.today,
        )

        self.client.force_authenticate(user=self.customer)
        response = self.client.get("/api/pets/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["name"], "Buddy")

    def test_support_can_see_all_pets(self):
        Pet.objects.create(
            owner=self.customer,
            name="Buddy",
            species=Pet.Species.DOG,
            birth_date=date(2022, 1, 1),
            coverage_start=self.today,
        )
        Pet.objects.create(
            owner=self.other_customer,
            name="Luna",
            species=Pet.Species.CAT,
            birth_date=date(2022, 2, 1),
            coverage_start=self.today,
        )

        self.client.force_authenticate(user=self.support)
        response = self.client.get("/api/pets/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 2)

    def test_birth_date_in_future_is_rejected(self):
        self.client.force_authenticate(user=self.customer)
        data = {**self.valid_pet_data, "birth_date": (self.today + timedelta(days=1)).isoformat()}

        response = self.client.post("/api/pets/", data, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_coverage_start_in_past_is_rejected(self):
        self.client.force_authenticate(user=self.customer)
        data = {
            **self.valid_pet_data,
            "coverage_start": (self.today - timedelta(days=1)).isoformat(),
        }

        response = self.client.post("/api/pets/", data, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_support_cannot_create_pet(self):
        self.client.force_authenticate(user=self.support)

        response = self.client.post("/api/pets/", self.valid_pet_data, format="json")

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_unauthenticated_cannot_list_pets(self):
        response = self.client.get("/api/pets/")

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_customer_cannot_see_other_customers_pet_detail(self):
        pet = Pet.objects.create(
            owner=self.other_customer,
            name="Secret",
            species=Pet.Species.DOG,
            birth_date=date(2022, 1, 1),
            coverage_start=self.today,
        )

        self.client.force_authenticate(user=self.customer)
        response = self.client.get(f"/api/pets/{pet.id}/")

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_owner_can_update_pet(self):
        pet = Pet.objects.create(
            owner=self.customer,
            name="Buddy",
            species=Pet.Species.DOG,
            birth_date=date(2022, 1, 1),
            coverage_start=self.today,
        )
        self.client.force_authenticate(user=self.customer)

        response = self.client.put(
            f"/api/pets/{pet.id}/",
            {
                "name": "Buddy Jr.",
                "species": "DOG",
                "birth_date": "2022-01-01",
                "coverage_start": self.today.isoformat(),
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["name"], "Buddy Jr.")

    def test_owner_can_delete_pet(self):
        pet = Pet.objects.create(
            owner=self.customer,
            name="Buddy",
            species=Pet.Species.DOG,
            birth_date=date(2022, 1, 1),
            coverage_start=self.today,
        )
        self.client.force_authenticate(user=self.customer)

        response = self.client.delete(f"/api/pets/{pet.id}/")

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Pet.objects.filter(id=pet.id).exists())

    def test_non_owner_cannot_update_pet(self):
        pet = Pet.objects.create(
            owner=self.other_customer,
            name="Secret",
            species=Pet.Species.DOG,
            birth_date=date(2022, 1, 1),
            coverage_start=self.today,
        )
        self.client.force_authenticate(user=self.customer)

        response = self.client.put(
            f"/api/pets/{pet.id}/",
            {
                "name": "Hacked",
                "species": "DOG",
                "birth_date": "2022-01-01",
                "coverage_start": self.today.isoformat(),
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_non_owner_cannot_delete_pet(self):
        pet = Pet.objects.create(
            owner=self.other_customer,
            name="Secret",
            species=Pet.Species.DOG,
            birth_date=date(2022, 1, 1),
            coverage_start=self.today,
        )
        self.client.force_authenticate(user=self.customer)

        response = self.client.delete(f"/api/pets/{pet.id}/")

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertTrue(Pet.objects.filter(id=pet.id).exists())

    def test_support_cannot_update_customer_pet(self):
        pet = Pet.objects.create(
            owner=self.customer,
            name="Buddy",
            species=Pet.Species.DOG,
            birth_date=date(2022, 1, 1),
            coverage_start=self.today,
        )
        self.client.force_authenticate(user=self.support)

        response = self.client.put(
            f"/api/pets/{pet.id}/",
            {
                "name": "Staff Edit",
                "species": "DOG",
                "birth_date": "2022-01-01",
                "coverage_start": self.today.isoformat(),
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_cannot_delete_pet_with_claims(self):
        pet = Pet.objects.create(
            owner=self.customer,
            name="Buddy",
            species=Pet.Species.DOG,
            birth_date=date(2022, 1, 1),
            coverage_start=self.today,
        )
        Claim.objects.create(
            owner=self.customer,
            pet=pet,
            invoice="invoices/test.pdf",
            invoice_sha256="a" * 64,
            invoice_date=self.today,
            date_of_event=self.today,
            amount=Decimal("100.00"),
        )
        self.client.force_authenticate(user=self.customer)

        response = self.client.delete(f"/api/pets/{pet.id}/")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertTrue(Pet.objects.filter(id=pet.id).exists())

    def test_coverage_end_is_365_day_inclusive_window(self):
        start = date(2026, 1, 1)
        pet = Pet.objects.create(
            owner=self.customer,
            name="Buddy",
            species=Pet.Species.DOG,
            birth_date=date(2022, 1, 1),
            coverage_start=start,
        )

        self.assertEqual(pet.coverage_end, date(2026, 12, 31))
        self.assertTrue(pet.is_covered(date(2026, 1, 1)))
        self.assertTrue(pet.is_covered(date(2026, 12, 31)))
        self.assertFalse(pet.is_covered(date(2027, 1, 1)))
        self.assertFalse(pet.is_covered(date(2025, 12, 31)))
