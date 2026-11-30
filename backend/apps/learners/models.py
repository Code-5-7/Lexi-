from datetime import date
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from apps.common.models import TimeStampedModel
from apps.users.models import LanguageChoice, UserRole


class LearningLevel(models.TextChoices):
    BEGINNER = "beginner", "Beginner"
    EARLY_READER = "early_reader", "Early Reader"
    INTERMEDIATE = "intermediate", "Intermediate"
    ADVANCED = "advanced", "Advanced"


class RelationshipType(models.TextChoices):
    PARENT = "parent", "Parent"
    GUARDIAN = "guardian", "Guardian"


class LearnerProfile(TimeStampedModel):
    """Minimal-PII learner profile linked 1:1 to a learner user."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="learner_profile",
    )
    birth_year = models.PositiveSmallIntegerField(null=True, blank=True)
    learning_level = models.CharField(
        max_length=32,
        choices=LearningLevel.choices,
        default=LearningLevel.BEGINNER,
    )
    preferred_reading_language = models.CharField(
        max_length=10,
        choices=LanguageChoice.choices,
        default=LanguageChoice.EN,
    )
    guardian_consent_given = models.BooleanField(default=False)
    guardian_consent_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True)

    def clean(self) -> None:
        super().clean()
        if self.user_id and self.user.role != UserRole.LEARNER:
            raise ValidationError(
                {"user": "LearnerProfile can only be linked to a user with role 'learner'."}
            )
        if self.birth_year is not None:
            current_year = date.today().year
            if self.birth_year < 1920 or self.birth_year > current_year:
                raise ValidationError(
                    {"birth_year": f"Birth year must be between 1920 and {current_year}."}
                )

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"LearnerProfile({self.user.username})"


class GuardianLearnerRelationship(TimeStampedModel):
    """Authorised link between a parent/guardian and a learner profile."""

    guardian = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="guardian_links",
    )
    learner = models.ForeignKey(
        LearnerProfile,
        on_delete=models.CASCADE,
        related_name="guardian_links",
    )
    relationship_type = models.CharField(
        max_length=20,
        choices=RelationshipType.choices,
        default=RelationshipType.PARENT,
    )
    is_primary = models.BooleanField(default=False)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["guardian", "learner"],
                name="unique_guardian_learner",
            )
        ]

    def clean(self) -> None:
        super().clean()
        if self.guardian_id and self.guardian.role != UserRole.GUARDIAN:
            raise ValidationError(
                {"guardian": "Guardian user must have role 'guardian'."}
            )

    def __str__(self) -> str:
        return f"{self.guardian.username} -> {self.learner.user.username}"


class EducatorLearnerRelationship(TimeStampedModel):
    """Authorised link between an educator and a learner profile."""

    educator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="educator_links",
    )
    learner = models.ForeignKey(
        LearnerProfile,
        on_delete=models.CASCADE,
        related_name="educator_links",
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["educator", "learner"],
                name="unique_educator_learner",
            )
        ]

    def clean(self) -> None:
        super().clean()
        if self.educator_id and self.educator.role != UserRole.EDUCATOR:
            raise ValidationError(
                {"educator": "Educator user must have role 'educator'."}
            )

    def __str__(self) -> str:
        return f"{self.educator.username} -> {self.learner.user.username}"
