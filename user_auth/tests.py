from django.test import TestCase, override_settings
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from .models import User


@override_settings(
    PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"]
)
class AuthenticationEndpointTests(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_registration_creates_custom_user(self):
        response = self.client.post(
            reverse("user-list"),
            {
                "username": "new.teacher",
                "password": "a-secure-registration-password",
                "email": "teacher@example.com",
                "first_name": "New",
                "last_name": "Teacher",
                "role": User.Role.TEACHER,
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        user = User.objects.get(username="new.teacher")
        self.assertTrue(user.check_password("a-secure-registration-password"))
        self.assertEqual(user.role, User.Role.TEACHER)
        self.assertNotIn("password", response.data)

    def test_login_response_includes_user_role(self):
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
        self.assertTrue(response.data["auth_token"])
        self.assertEqual(response.data["role"], User.Role.STUDENT)
