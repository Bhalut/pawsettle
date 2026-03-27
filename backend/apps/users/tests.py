from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apps.users.models import User


class AuthenticationApiTests(APITestCase):
    def test_register_login_and_fetch_me(self):
        register_response = self.client.post(
            reverse("register"),
            {
                "email": "customer@example.com",
                "password": "StrongPassword123!",
                "first_name": "Casey",
                "last_name": "Customer",
            },
            format="json",
        )

        self.assertEqual(register_response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(User.objects.filter(email="customer@example.com").exists())

        login_response = self.client.post(
            reverse("token_obtain_pair"),
            {
                "email": "customer@example.com",
                "password": "StrongPassword123!",
            },
            format="json",
        )

        self.assertEqual(login_response.status_code, status.HTTP_200_OK)
        self.assertIn("access_token", login_response.cookies)

        # Subsequent requests carry cookies automatically with the test client
        me_response = self.client.get(reverse("me"))

        self.assertEqual(me_response.status_code, status.HTTP_200_OK)
        self.assertEqual(me_response.data["email"], "customer@example.com")
        self.assertEqual(me_response.data["role"], User.Role.CUSTOMER)

    def test_register_duplicate_email_is_rejected(self):
        User.objects.create_user(email="taken@example.com", password="StrongPassword123!")

        response = self.client.post(
            reverse("register"),
            {
                "email": "taken@example.com",
                "password": "AnotherStrong123!",
                "first_name": "Dup",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_register_duplicate_email_case_insensitive(self):
        User.objects.create_user(email="user@example.com", password="StrongPassword123!")

        response = self.client.post(
            reverse("register"),
            {
                "email": "USER@Example.COM",
                "password": "AnotherStrong123!",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_register_weak_password_is_rejected(self):
        response = self.client.post(
            reverse("register"),
            {
                "email": "newuser@example.com",
                "password": "123",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_register_missing_email_is_rejected(self):
        response = self.client.post(
            reverse("register"),
            {"password": "StrongPassword123!"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_login_wrong_password_fails(self):
        User.objects.create_user(email="user@example.com", password="CorrectPass123!")

        response = self.client.post(
            reverse("token_obtain_pair"),
            {"email": "user@example.com", "password": "WrongPass456!"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_me_requires_authentication(self):
        response = self.client.get(reverse("me"))

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_email_is_normalised_to_lowercase(self):
        self.client.post(
            reverse("register"),
            {
                "email": "MixedCase@Example.COM",
                "password": "StrongPassword123!",
            },
            format="json",
        )

        self.assertTrue(User.objects.filter(email="mixedcase@example.com").exists())
        self.assertFalse(User.objects.filter(email="MixedCase@Example.COM").exists())

    def test_default_role_is_customer(self):
        self.client.post(
            reverse("register"),
            {
                "email": "newcustomer@example.com",
                "password": "StrongPassword123!",
            },
            format="json",
        )

        user = User.objects.get(email="newcustomer@example.com")
        self.assertEqual(user.role, User.Role.CUSTOMER)

    def test_refresh_token_rotates_and_blacklists_old_token(self):
        User.objects.create_user(email="refresh@example.com", password="StrongPassword123!")

        login_response = self.client.post(
            reverse("token_obtain_pair"),
            {"email": "refresh@example.com", "password": "StrongPassword123!"},
            format="json",
        )
        self.assertEqual(login_response.status_code, status.HTTP_200_OK)
        self.assertIn("refresh_token", login_response.cookies)

        old_access = login_response.cookies["access_token"].value
        old_refresh = login_response.cookies["refresh_token"].value

        refresh_response = self.client.post(reverse("token_refresh"), format="json")
        self.assertEqual(refresh_response.status_code, status.HTTP_200_OK)

        new_access = refresh_response.cookies["access_token"].value
        new_refresh = refresh_response.cookies["refresh_token"].value

        self.assertNotEqual(old_access, new_access)
        self.assertNotEqual(old_refresh, new_refresh)

        self.client.cookies.clear()
        self.client.cookies["refresh_token"] = old_refresh

        blacklist_response = self.client.post(reverse("token_refresh"), format="json")
        self.assertEqual(blacklist_response.status_code, status.HTTP_401_UNAUTHORIZED)
