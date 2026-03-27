from datetime import date
from typing import cast

from rest_framework import status
from rest_framework.response import Response
from rest_framework.test import APIClient, APITestCase

from apps.pets.models import Pet
from apps.users.models import User


class CacheHeaderTests(APITestCase):
    """Tests for ETag, Cache-Control, and 304 Not Modified behaviour."""

    client: APIClient

    def setUp(self):
        self.customer = User.objects.create_user(
            email="cache-customer@example.com", password="StrongPassword123!"
        )
        self.support = User.objects.create_user(
            email="cache-support@example.com",
            password="StrongPassword123!",
            role=User.Role.SUPPORT,
        )
        self.pet = Pet.objects.create(
            owner=self.customer,
            name="Cacher",
            species=Pet.Species.CAT,
            birth_date=date(2022, 4, 10),
            coverage_start=date(2025, 3, 26),
        )

    # -- ETag and Cache-Control present on GET --

    def test_list_claims_returns_etag_and_cache_control(self):
        self.client.force_authenticate(user=self.customer)
        response = cast(Response, self.client.get("/api/claims/"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("ETag", response)
        self.assertEqual(response["Cache-Control"], "private, no-cache")

    def test_list_pets_returns_etag_and_cache_control(self):
        self.client.force_authenticate(user=self.customer)
        response = cast(Response, self.client.get("/api/pets/"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("ETag", response)
        self.assertEqual(response["Cache-Control"], "private, no-cache")

    def test_me_endpoint_returns_etag_and_cache_control(self):
        self.client.force_authenticate(user=self.customer)
        response = cast(Response, self.client.get("/api/auth/me/"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("ETag", response)
        self.assertEqual(response["Cache-Control"], "private, no-cache")

    def test_support_claims_returns_etag_and_cache_control(self):
        self.client.force_authenticate(user=self.support)
        response = cast(Response, self.client.get("/api/support/claims/"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("ETag", response)
        self.assertEqual(response["Cache-Control"], "private, no-cache")

    # -- Vary header --

    def test_get_response_includes_vary_authorization(self):
        self.client.force_authenticate(user=self.customer)
        response = cast(Response, self.client.get("/api/claims/"))

        self.assertIn("Authorization", response.get("Vary", ""))

    # -- 304 Not Modified --

    def test_conditional_get_returns_304_when_etag_matches(self):
        self.client.force_authenticate(user=self.customer)

        first = cast(Response, self.client.get("/api/claims/"))
        etag = first["ETag"]

        second = cast(Response, self.client.get("/api/claims/", HTTP_IF_NONE_MATCH=etag))

        self.assertEqual(second.status_code, status.HTTP_304_NOT_MODIFIED)
        self.assertEqual(second.content, b"")

    def test_conditional_get_returns_200_when_etag_does_not_match(self):
        self.client.force_authenticate(user=self.customer)

        response = cast(
            Response,
            self.client.get("/api/claims/", HTTP_IF_NONE_MATCH='"stale-etag"'),
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    # -- POST gets no-store --

    def test_post_response_has_no_store_cache_control(self):
        self.client.force_authenticate(user=self.customer)

        response = cast(
            Response,
            self.client.post(
                "/api/auth/register/",
                {
                    "email": "new-cache@example.com",
                    "password": "StrongPassword123!",
                },
                format="json",
            ),
        )

        # Register is a POST → should get no-store
        self.assertEqual(response["Cache-Control"], "no-store")
