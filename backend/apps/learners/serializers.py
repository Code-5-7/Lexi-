from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.db import transaction
from django.utils import timezone
from rest_framework import serializers
from apps.users.models import LanguageChoice, UserPreferences, UserRole
from .models import GuardianLearnerRelationship, LearnerProfile, LearningLevel, RelationshipType

User = get_user_model()


class LearnerProfileSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)
    display_name = serializers.CharField(source="user.display_name", read_only=True)

    class Meta:
        model = LearnerProfile
        fields = (
            "id",
            "username",
            "display_name",
            "birth_year",
            "learning_level",
            "preferred_reading_language",
            "guardian_consent_given",
            "guardian_consent_at",
            "notes",
            "created_at",
        )
        read_only_fields = ("id", "guardian_consent_at", "created_at")


class GuardianCreateLearnerSerializer(serializers.Serializer):
    """Allows a guardian to provision a child/learner account without an email address."""

    username = serializers.CharField(max_length=150)
    password = serializers.CharField(write_only=True, min_length=8)
    display_name = serializers.CharField(max_length=120, required=False, allow_blank=True)
    birth_year = serializers.IntegerField(required=False, allow_null=True)
    learning_level = serializers.ChoiceField(
        choices=LearningLevel.choices, default=LearningLevel.BEGINNER
    )
    preferred_reading_language = serializers.ChoiceField(
        choices=LanguageChoice.choices, default=LanguageChoice.EN
    )
    relationship_type = serializers.ChoiceField(
        choices=RelationshipType.choices, default=RelationshipType.PARENT
    )
    guardian_consent_given = serializers.BooleanField()

    def validate_username(self, value: str) -> str:
        cleaned = value.strip()
        if User.objects.filter(username=cleaned).exists():
            raise serializers.ValidationError("This username is already taken.")
        return cleaned

    def validate_password(self, value: str) -> str:
        validate_password(value)
        return value

    def validate_guardian_consent_given(self, value: bool) -> bool:
        if not value:
            raise serializers.ValidationError(
                "Guardian consent is required to create a learner profile."
            )
        return value

    @transaction.atomic
    def create(self, validated_data):
        guardian = self.context["request"].user
        preferred_language = validated_data.get(
            "preferred_reading_language", LanguageChoice.EN
        )

        learner_user = User.objects.create_user(
            username=validated_data["username"],
            password=validated_data["password"],
            email=None,
            display_name=validated_data.get("display_name", ""),
            role=UserRole.LEARNER,
        )
        UserPreferences.objects.create(
            user=learner_user, preferred_language=preferred_language
        )

        profile = LearnerProfile(
            user=learner_user,
            birth_year=validated_data.get("birth_year"),
            learning_level=validated_data.get("learning_level", LearningLevel.BEGINNER),
            preferred_reading_language=preferred_language,
            guardian_consent_given=True,
            guardian_consent_at=timezone.now(),
        )
        profile.full_clean()
        profile.save()

        GuardianLearnerRelationship.objects.create(
            guardian=guardian,
            learner=profile,
            relationship_type=validated_data.get(
                "relationship_type", RelationshipType.PARENT
            ),
            is_primary=True,
        )
        return profile
