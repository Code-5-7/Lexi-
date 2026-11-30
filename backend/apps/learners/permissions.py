from rest_framework import permissions
from apps.users.models import UserRole


def is_authorised_for_learner(user, learner_profile) -> bool:
    """Return True iff user is the learner, a linked guardian, an active linked educator, or admin."""
    if not user or not user.is_authenticated:
        return False
    if user.role == UserRole.ADMIN or user.is_superuser:
        return True
    if user.role == UserRole.LEARNER:
        return learner_profile.user_id == user.id
    if user.role == UserRole.GUARDIAN:
        return learner_profile.guardian_links.filter(guardian=user).exists()
    if user.role == UserRole.EDUCATOR:
        return learner_profile.educator_links.filter(
            educator=user, is_active=True
        ).exists()
    return False


class IsAuthorisedForLearner(permissions.BasePermission):
    """Object-level permission preventing cross-learner IDOR."""

    def has_object_permission(self, request, view, obj):
        return is_authorised_for_learner(request.user, obj)
