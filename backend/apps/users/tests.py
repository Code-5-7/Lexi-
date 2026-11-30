from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.tokens import default_token_generator
from django.urls import reverse
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from rest_framework import status
from rest_framework.test import APITestCase

User = get_user_model()


class AuthenticationTests(APITestCase):
    def test_learner_can_register_without_email_and_receives_httponly_cookies(self):
        response = self.client.post(
            reverse("auth-register"),
            {
                "username": "amina_reader",
                "password": "StrongPassword123!",
                "display_name": "Amina",
                "role": "learner",
                "preferred_language": "sw",
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        data = response.json()
        self.assertEqual(data["user"]["username"], "amina_reader")
        self.assertIsNone(data["user"]["email"])
        self.assertEqual(data["user"]["role"], "learner")
        self.assertEqual(data["user"]["preferences"]["preferred_language"], "sw")
        self.assertIn(settings.JWT_COOKIE_ACCESS_NAME, response.cookies)
        self.assertIn(settings.JWT_COOKIE_REFRESH_NAME, response.cookies)
        self.assertTrue(response.cookies[settings.JWT_COOKIE_ACCESS_NAME]["httponly"])
        self.assertTrue(response.cookies[settings.JWT_COOKIE_REFRESH_NAME]["httponly"])

    def test_cannot_self_register_as_admin(self):
        response = self.client.post(
            reverse("auth-register"),
            {
                "username": "bad_actor",
                "password": "StrongPassword123!",
                "role": "admin",
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_unauthenticated_users_me_rejected(self):
        response = self.client.get(reverse("users-me"))
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_login_me_update_refresh_and_logout_flow(self):
        User.objects.create_user(
            username="juma_learner",
            password="StrongPassword123!",
            role="learner",
            display_name="Juma",
        )

        # Login
        login_res = self.client.post(
            reverse("auth-login"),
            {"username": "juma_learner", "password": "StrongPassword123!"},
            format="json",
        )
        self.assertEqual(login_res.status_code, status.HTTP_200_OK)

        # Get /users/me/ using cookie set on APIClient
        me_res = self.client.get(reverse("users-me"))
        self.assertEqual(me_res.status_code, status.HTTP_200_OK)
        self.assertEqual(me_res.json()["username"], "juma_learner")

        # Update /users/me/
        patch_res = self.client.patch(
            reverse("users-me"),
            {
                "display_name": "Juma K.",
                "preferences": {"preferred_language": "sw", "high_contrast": True},
            },
            format="json",
        )
        self.assertEqual(patch_res.status_code, status.HTTP_200_OK)
        self.assertEqual(patch_res.json()["display_name"], "Juma K.")
        self.assertEqual(
            patch_res.json()["preferences"]["preferred_language"], "sw"
        )
        self.assertTrue(patch_res.json()["preferences"]["high_contrast"])

        # Refresh token rotates cookie
        old_refresh = self.client.cookies[settings.JWT_COOKIE_REFRESH_NAME].value
        refresh_res = self.client.post(reverse("auth-refresh"))
        self.assertEqual(refresh_res.status_code, status.HTTP_200_OK)
        new_refresh = self.client.cookies[settings.JWT_COOKIE_REFRESH_NAME].value
        self.assertNotEqual(old_refresh, new_refresh)

        # Logout clears cookies and blacklists refresh token
        logout_res = self.client.post(reverse("auth-logout"))
        self.assertEqual(logout_res.status_code, status.HTTP_200_OK)
        self.assertEqual(
            self.client.cookies[settings.JWT_COOKIE_ACCESS_NAME].value, ""
        )

    def test_password_change_and_reset_workflow(self):
        user = User.objects.create_user(
            username="educator_jane",
            email="jane@example.com",
            password="OldPassword123!",
            role="educator",
        )
        self.client.post(
            reverse("auth-login"),
            {"username": "educator_jane", "password": "OldPassword123!"},
            format="json",
        )

        # Change password
        change_res = self.client.post(
            reverse("auth-password-change"),
            {
                "old_password": "OldPassword123!",
                "new_password": "NewPassword456!",
            },
            format="json",
        )
        self.assertEqual(change_res.status_code, status.HTTP_200_OK)
        user.refresh_from_db()
        self.assertTrue(user.check_password("NewPassword456!"))

        # Request reset
        req_res = self.client.post(
            reverse("auth-password-reset"),
            {"email": "jane@example.com"},
            format="json",
        )
        self.assertEqual(req_res.status_code, status.HTTP_200_OK)

        # Confirm reset
        uid = urlsafe_base64_encode(force_bytes(user.pk))
        token = default_token_generator.make_token(user)
        confirm_res = self.client.post(
            reverse("auth-password-reset-confirm"),
            {
                "uid": uid,
                "token": token,
                "new_password": "ResetPassword789!",
            },
            format="json",
        )
        self.assertEqual(confirm_res.status_code, status.HTTP_200_OK)
        user.refresh_from_db()
        self.assertTrue(user.check_password("ResetPassword789!"))
