from django.contrib.auth import authenticate, get_user_model
from django.utils import timezone
from rest_framework import serializers
from rest_framework_simplejwt.tokens import RefreshToken, AccessToken
from rest_framework_simplejwt.exceptions import TokenError

from .models import RevokedToken

User = get_user_model()


class UserPublicSerializer(serializers.ModelSerializer):

    class Meta:
        model = User
        fields = (
            "id",
            "email",
            "username",
            "middle_name",
            "phone_number",
            "photo",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "email", "created_at", "updated_at")


class RegisterSerializer(serializers.ModelSerializer):

    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = (
            "email",
            "password",
            "username",
            "middle_name",
            "phone_number",
            "photo",
        )

    def create(self, validated_data):
        password = validated_data.pop("password")

        user = User.objects.create_user(password=password, **validated_data)
        return user


class LoginSerializer(serializers.Serializer):

    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    access = serializers.CharField(read_only=True)
    refresh = serializers.CharField(read_only=True)

    def validate(self, attrs):
        email = attrs.get("email", "").strip().lower()
        password = attrs.get("password")

        user = authenticate(
            request=self.context.get("request"),
            username=email,
            password=password,
        )
        if not user:
            raise serializers.ValidationError({"detail": "Invalid email or password"})
        if not user.is_active:
            raise serializers.ValidationError({"detail": "The user is not active"})

        refresh = RefreshToken.for_user(user)

        return {
            "refresh": str(refresh),
            "access": str(refresh.access_token),
        }


class LogoutSerializer(serializers.Serializer):

    refresh = serializers.CharField(required=True)

    def validate(self, attrs):
        token_str = attrs["refresh"]

        try:
            token = RefreshToken(token_str)
        except TokenError:
            raise serializers.ValidationError({"refresh": "Incorrect or expired refresh token"})

        jti = token.get("jti")
        exp = token.get("exp")
        if not jti or not exp:
            raise serializers.ValidationError({"refresh": "Not in the token jti/exp"})

        expires_at = timezone.datetime.fromtimestamp(exp, tz=timezone.get_current_timezone())


        RevokedToken.objects.get_or_create(
            jti=jti,
            defaults={
                "token_type": RevokedToken.TOKEN_REFRESH,
                "expires_at": expires_at,
            },
        )
        return attrs