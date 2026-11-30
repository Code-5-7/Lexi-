from django.contrib.auth import authenticate, get_user_model
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.tokens import default_token_generator
from django.db import transaction
from django.utils import timezone
from django.utils.encoding import force_str
from django.utils.http import urlsafe_base64_decode
from rest_framework import serializers
from apps.learners.models import LearnerProfile
from .models import LanguageChoice, UserPreferences, UserRole

User = get_user_model()

PUBLIC_REGISTER_ROLES = (
    UserRole.LEARNER,
    UserRole.GUARDIAN,
    UserRole.EDUCATOR,
)


class UserPreferencesSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserPreferences
        fields = ("preferred_language", "high_contrast", "reduced_motion")


class LearnerProfileSummarySerializer(serializers.ModelSerializer):
    class Meta:
        model = LearnerProfile
        fields = (
            "id",
            "birth_year",
            "learning_level",
            "preferred_reading_language",
            "guardian_consent_given",
            "guardian_consent_at",
        )
        read_only_fields = ("id", "guardian_consent_at")


class UserSerializer(serializers.ModelSerializer):
    preferences = UserPreferencesSerializer(read_only=True)
    learner_profile = LearnerProfileSummarySerializer(read_only=True)

    class Meta:
        model = User
        fields = (
            "id",
            "username",
            "email",
            "role",
            "display_name",
            "date_joined",
            "preferences",
            "learner_profile",
        )
        read_only_fields = ("id", "username", "role", "date_joined")


class UserUpdateSerializer(serializers.ModelSerializer):
    preferences = UserPreferencesSerializer(required=False)

    class Meta:
        model = User
        fields = ("display_name", "email", "preferences")

    def validate_email(self, value):
        if not value:
            return None
        cleaned = value.strip()
        qs = User.objects.filter(email=cleaned).exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError("This email is already in use.")
        return cleaned

    def update(self, instance, validated_data):
        prefs_data = validated_data.pop("preferences", None)
        for attr, val in validated_data.items():
            setattr(instance, attr, val)
        instance.full_clean(exclude=["password"])
        instance.save()

        if prefs_data is not None:
            prefs, _ = UserPreferences.objects.get_or_create(user=instance)
            for attr, val in prefs_data.items():
                setattr(prefs, attr, val)
            prefs.save()

        return instance


class RegisterSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150)
    password = serializers.CharField(write_only=True, min_length=8)
    email = serializers.EmailField(required=False, allow_blank=True, allow_null=True)
    display_name = serializers.CharField(max_length=120, required=False, allow_blank=True)
    role = serializers.ChoiceField(choices=PUBLIC_REGISTER_ROLES, default=UserRole.LEARNER)
    preferred_language = serializers.ChoiceField(
        choices=LanguageChoice.choices, default=LanguageChoice.EN
    )
    birth_year = serializers.IntegerField(required=False, allow_null=True)
    guardian_consent_given = serializers.BooleanField(required=False, default=False)

    def validate_username(self, value: str) -> str:
        cleaned = value.strip()
        if User.objects.filter(username=cleaned).exists():
            raise serializers.ValidationError("This username is already taken.")
        return cleaned

    def validate_email(self, value: str | None) -> str | None:
        if not value:
            return None
        cleaned = value.strip()
        if cleaned and User.objects.filter(email=cleaned).exists():
            raise serializers.ValidationError("This email is already registered.")
        return cleaned or None

    def validate_password(self, value: str) -> str:
        validate_password(value)
        return value

    @transaction.atomic
    def create(self, validated_data):
        preferred_language = validated_data.pop("preferred_language", LanguageChoice.EN)
        birth_year = validated_data.pop("birth_year", None)
        guardian_consent_given = validated_data.pop("guardian_consent_given", False)

        user = User.objects.create_user(
            username=validated_data["username"],
            password=validated_data["password"],
            email=validated_data.get("email"),
            display_name=validated_data.get("display_name", ""),
            role=validated_data.get("role", UserRole.LEARNER),
        )
        UserPreferences.objects.create(
            user=user, preferred_language=preferred_language
        )

        if user.role == UserRole.LEARNER:
            profile = LearnerProfile(
                user=user,
                birth_year=birth_year,
                preferred_reading_language=preferred_language,
                guardian_consent_given=guardian_consent_given,
                guardian_consent_at=timezone.now() if guardian_consent_given else None,
            )
            profile.full_clean()
            profile.save()

        return user


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        username = attrs.get("username", "").strip()
        password = attrs.get("password", "")
        user = authenticate(username=username, password=password)
        if user is None:
            raise serializers.ValidationError("Invalid username or password.")
        if not user.is_active:
            raise serializers.ValidationError("This account is inactive.")
        attrs["user"] = user
        return attrs


class PasswordChangeSerializer(serializers.Serializer):
    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, min_length=8)

    def validate_old_password(self, value: str) -> str:
        user = self.context["request"].user
        if not user.check_password(value):
            raise serializers.ValidationError("Current password is incorrect.")
        return value

    def validate_new_password(self, value: str) -> str:
        validate_password(value, user=self.context["request"].user)
        return value


class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()


class PasswordResetConfirmSerializer(serializers.Serializer):
    uid = serializers.CharField()
    token = serializers.CharField()
    new_password = serializers.CharField(write_only=True, min_length=8)

    def validate(self, attrs):
        try:
            user_id = force_str(urlsafe_base64_decode(attrs["uid"]))
            user = User.objects.get(pk=user_id)
        except (TypeError, ValueError, OverflowError, User.DoesNotExist):
            raise serializers.ValidationError("Invalid password reset link.")

        if not default_token_generator.check_token(user, attrs["token"]):
            raise serializers.ValidationError("Invalid or expired password reset token.")

        validate_password(attrs["new_password"], user=user)
        attrs["user"] = user
        return attrs
