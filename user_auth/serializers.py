from rest_framework import serializers
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.tokens import RefreshToken

from .models import User


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = (
            "id",
            "username",
            "email",
            "first_name",
            "middle_name",
            "last_name",
            "full_name",
            "role",
            "gender",
            "date_of_birth",
            "phone_number",
            "address",
            "guardian_name",
            "guardian_phone_number",
        )
        read_only_fields = ("id", "full_name")


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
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
        read_only_fields = ("id",)
        extra_kwargs = {
            "email": {"required": False, "allow_blank": True},
            "middle_name": {"required": False, "allow_blank": True},
            "role": {"required": False},
            "gender": {"required": False, "allow_blank": True},
            "date_of_birth": {"required": False, "allow_null": True},
            "phone_number": {"required": False, "allow_blank": True},
            "address": {"required": False, "allow_blank": True},
            "guardian_name": {"required": False, "allow_blank": True},
            "guardian_phone_number": {"required": False, "allow_blank": True},
        }

    def validate_email(self, value):
        return value or None

    def create(self, validated_data):
        password = validated_data.pop("password")
        return User.objects.create_user(password=password, **validated_data)


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):
        data = super().validate(attrs)
        # data["user"] = UserSerializer(self.user).data
        data["role"] = self.user.role
        return data


class LogoutSerializer(serializers.Serializer):
    refresh = serializers.CharField()

    def validate(self, attrs):
        self.token = attrs["refresh"]
        return attrs

    def save(self, **kwargs):
        try:
            RefreshToken(self.token).blacklist()
        except TokenError as exc:
            raise serializers.ValidationError({"refresh": "Invalid or expired token."}) from exc
