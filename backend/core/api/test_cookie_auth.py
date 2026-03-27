from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apps.users.models import User
from core.api.cookie_auth import REFRESH_COOKIE
from core.api.cookie_auth_backend import ACCESS_COOKIE


class CookieAuthTests(APITestCase):
    """Tests for CookieJWTAuthentication and related auth views (V1)."""

    def setUp(self):
        self.user = User.objects.create_user(
            email="auth-test@example.com", password="StrongPassword123!"
        )

    def test_login_sets_httponly_cookies_and_does_not_return_tokens_in_body(self):
        response = self.client.post(
            reverse("token_obtain_pair"),
            {"email": "auth-test@example.com", "password": "StrongPassword123!"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        # Tokens should not be in the JSON payload
        self.assertNotIn("access", response.data)
        self.assertNotIn("refresh", response.data)
        self.assertEqual(response.data["detail"], "Login successful.")

        # Cookies should be set
        self.assertIn(ACCESS_COOKIE, response.cookies)
        self.assertIn(REFRESH_COOKIE, response.cookies)

        # Assert HttpOnly
        self.assertTrue(response.cookies[ACCESS_COOKIE]["httponly"])
        self.assertTrue(response.cookies[REFRESH_COOKIE]["httponly"])

    def test_authenticated_request_using_cookie(self):
        # 1. Login
        login_response = self.client.post(
            reverse("token_obtain_pair"),
            {"email": "auth-test@example.com", "password": "StrongPassword123!"},
            format="json",
        )
        access_token = login_response.cookies[ACCESS_COOKIE].value

        # 2. Make authenticated request via cookie (me endpoint)
        self.client.cookies[ACCESS_COOKIE] = access_token
        response = self.client.get(reverse("me"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["email"], "auth-test@example.com")

    def test_refresh_token_rotation_via_cookies(self):
        # 1. Login
        login_response = self.client.post(
            reverse("token_obtain_pair"),
            {"email": "auth-test@example.com", "password": "StrongPassword123!"},
            format="json",
        )
        old_access = login_response.cookies[ACCESS_COOKIE].value
        old_refresh = login_response.cookies[REFRESH_COOKIE].value

        # 2. Refresh
        self.client.cookies[REFRESH_COOKIE] = old_refresh
        refresh_response = self.client.post(reverse("token_refresh"), format="json")

        self.assertEqual(refresh_response.status_code, status.HTTP_200_OK)
        self.assertNotIn("access", refresh_response.data)

        new_access = refresh_response.cookies[ACCESS_COOKIE].value
        new_refresh = refresh_response.cookies[REFRESH_COOKIE].value

        self.assertNotEqual(old_access, new_access)
        # Because ROTATE_REFRESH_TOKENS=True, we should get a new refresh token too
        self.assertNotEqual(old_refresh, new_refresh)

    def test_logout_clears_cookies(self):
        # 1. Login
        login_response = self.client.post(
            reverse("token_obtain_pair"),
            {"email": "auth-test@example.com", "password": "StrongPassword123!"},
            format="json",
        )
        self.client.cookies[ACCESS_COOKIE] = login_response.cookies[ACCESS_COOKIE].value
        self.client.cookies[REFRESH_COOKIE] = login_response.cookies[REFRESH_COOKIE].value

        # 2. Logout
        logout_response = self.client.post(reverse("logout"))
        self.assertEqual(logout_response.status_code, status.HTTP_200_OK)

        # 3. Check cookies are cleared (max-age 0 or empty string)
        self.assertEqual(logout_response.cookies[ACCESS_COOKIE].value, "")
        self.assertEqual(logout_response.cookies[REFRESH_COOKIE].value, "")
