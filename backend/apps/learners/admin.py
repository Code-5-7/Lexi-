from django.contrib import admin
from .models import (
    EducatorLearnerRelationship,
    GuardianLearnerRelationship,
    LearnerProfile,
)


@admin.register(LearnerProfile)
class LearnerProfileAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "learning_level",
        "preferred_reading_language",
        "guardian_consent_given",
    )
    list_filter = ("learning_level", "preferred_reading_language", "guardian_consent_given")
    search_fields = ("user__username", "user__display_name")


@admin.register(GuardianLearnerRelationship)
class GuardianLearnerRelationshipAdmin(admin.ModelAdmin):
    list_display = ("guardian", "learner", "relationship_type", "is_primary")


@admin.register(EducatorLearnerRelationship)
class EducatorLearnerRelationshipAdmin(admin.ModelAdmin):
    list_display = ("educator", "learner", "is_active")
