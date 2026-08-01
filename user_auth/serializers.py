"""Djoser serializers tailored to the project's custom user model."""

from djoser.serializers import TokenSerializer, UserCreateSerializer
from rest_framework import serializers

from .models import User


class CustomUserCreateSerializer(UserCreateSerializer):
    """Create users while exposing the profile fields owned by ``User``."""

    class Meta(UserCreateSerializer.Meta):
        model = User
        fields = (
            "id",
            "username",
            "password",
            "email",
            "first_name",
            "middle_name",
            "last_name",
            "role",
            "gender",
            "date_of_birth",
            "phone_number",
            "address",
            "guardian_name",
            "guardian_phone_number",
        )


class CustomTokenSerializer(TokenSerializer):
    """Return authorization context together with a newly issued token."""

    role = serializers.CharField(source="user.role", read_only=True)

    class Meta(TokenSerializer.Meta):
        fields = (*TokenSerializer.Meta.fields, "role")
