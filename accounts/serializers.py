from django.contrib.auth import get_user_model
from rest_framework import serializers

from .services.auth import AuthError, login

User = get_user_model()


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    password_repeat = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ("email", "last_name", "first_name", "middle_name", "password", "password_repeat")

    def validate(self, attrs):
        if attrs["password"] != attrs["password_repeat"]:
            raise serializers.ValidationError({"password_repeat": "Passwords do not match"})
        return attrs

    def create(self, validated_data):
        password = validated_data.pop("password")
        validated_data.pop("password_repeat")
        return User.objects.create_user(password=password, **validated_data)


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)
    access = serializers.CharField(read_only=True)
    refresh = serializers.CharField(read_only=True)

    def validate(self, attrs):
        try:
            result = login(email=attrs["email"], password=attrs["password"])
        except AuthError as exc:
            raise serializers.ValidationError({"detail": str(exc)})

        return {"access": result.tokens.access, "refresh": result.tokens.refresh}


class MeSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "email", "last_name", "first_name", "middle_name", "is_active", "date_joined", "updated_at")
        read_only_fields = ("id", "email", "is_active", "date_joined", "updated_at")
