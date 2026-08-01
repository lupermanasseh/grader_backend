from django.test import TestCase, override_settings
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient
from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken

from .models import User


@override_settings(
    PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"]
)
class AuthenticationEndpointTests(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_registration_creates_user_with_required_fields_only(self):
        response = self.client.post(
            reverse("register"),
            {
                "username": "new.student",
                "password": "a-secure-registration-password",
                "first_name": "New",
                "last_name": "Student",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        user = User.objects.get(username="new.student")
        self.assertTrue(user.check_password("a-secure-registration-password"))
        self.assertEqual(user.role, User.Role.STUDENT)
        self.assertNotIn("password", response.data)

    def test_registration_creates_user_with_optional_profile_fields(self):
        response = self.client.post(
            reverse("register"),
            {
                "username": "new.teacher",
                "password": "a-secure-registration-password",
                "email": "teacher@example.com",
                "first_name": "New",
                "middle_name": "Example",
                "last_name": "Teacher",
                "role": User.Role.TEACHER,
                "gender": User.Gender.FEMALE,
                "date_of_birth": "1990-05-12",
                "phone_number": "08012345678",
                "address": "12 School Road",
                "guardian_name": "Guardian Name",
                "guardian_phone_number": "08087654321",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        user = User.objects.get(username="new.teacher")
        self.assertEqual(user.email, "teacher@example.com")
        self.assertEqual(user.role, User.Role.TEACHER)
        self.assertEqual(user.middle_name, "Example")
        self.assertNotIn("password", response.data)

    def test_login_response_includes_tokens_and_user_role(self):
        User.objects.create_user(
            username="student",
            password="a-secure-login-password",
            first_name="Example",
            last_name="Student",
            role=User.Role.STUDENT,
        )

        response = self.client.post(
            reverse("login"),
            {
                "username": "student",
                "password": "a-secure-login-password",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data["access"])
        self.assertTrue(response.data["refresh"])
        self.assertEqual(response.data["role"], User.Role.STUDENT)
        self.assertEqual(response.data["user"]["username"], "student")

    def test_me_returns_current_user_with_bearer_token(self):
        login_response = self._login_user()

        response = self.client.get(
            reverse("me"),
            HTTP_AUTHORIZATION=f"Bearer {login_response.data['access']}",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["username"], "student")
        self.assertEqual(response.data["role"], User.Role.STUDENT)

    def test_me_rejects_unauthenticated_request(self):
        response = self.client.get(reverse("me"))

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_refresh_returns_new_access_token(self):
        login_response = self._login_user()

        response = self.client.post(
            reverse("token_refresh"),
            {"refresh": login_response.data["refresh"]},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data["access"])

    def test_logout_blacklists_refresh_token(self):
        login_response = self._login_user()

        response = self.client.post(
            reverse("logout"),
            {"refresh": login_response.data["refresh"]},
            format="json",
            HTTP_AUTHORIZATION=f"Bearer {login_response.data['access']}",
        )

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(BlacklistedToken.objects.count(), 1)

    def _login_user(self):
        User.objects.create_user(
            username="student",
            password="a-secure-login-password",
            first_name="Example",
            last_name="Student",
            role=User.Role.STUDENT,
        )
        return self.client.post(
            reverse("login"),
            {
                "username": "student",
                "password": "a-secure-login-password",
            },
            format="json",
        )
