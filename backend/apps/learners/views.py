from drf_spectacular.utils import extend_schema
from rest_framework import generics, permissions, status
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from apps.users.models import UserRole
from .models import LearnerProfile
from .permissions import IsAuthorisedForLearner
from .serializers import GuardianCreateLearnerSerializer, LearnerProfileSerializer


class LearnerListCreateView(generics.ListCreateAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = LearnerProfileSerializer

    def get_queryset(self):
        user = self.request.user
        if user.role == UserRole.ADMIN or user.is_superuser:
            return LearnerProfile.objects.select_related("user").all()
        if user.role == UserRole.LEARNER:
            return LearnerProfile.objects.select_related("user").filter(user=user)
        if user.role == UserRole.GUARDIAN:
            return LearnerProfile.objects.select_related("user").filter(
                guardian_links__guardian=user
            )
        if user.role == UserRole.EDUCATOR:
            return LearnerProfile.objects.select_related("user").filter(
                educator_links__educator=user, educator_links__is_active=True
            )
        return LearnerProfile.objects.none()

    @extend_schema(
        request=GuardianCreateLearnerSerializer,
        responses={201: LearnerProfileSerializer},
        tags=["Learners"],
    )
    def post(self, request, *args, **kwargs):
        if request.user.role not in (UserRole.GUARDIAN, UserRole.ADMIN):
            raise PermissionDenied(
                "Only guardians or administrators can create linked learner profiles."
            )
        serializer = GuardianCreateLearnerSerializer(
            data=request.data, context={"request": request}
        )
        serializer.is_valid(raise_exception=True)
        profile = serializer.save()
        return Response(
            LearnerProfileSerializer(profile).data, status=status.HTTP_201_CREATED
        )


class LearnerDetailView(generics.RetrieveUpdateAPIView):
    permission_classes = [permissions.IsAuthenticated, IsAuthorisedForLearner]
    serializer_class = LearnerProfileSerializer
    queryset = LearnerProfile.objects.select_related("user").all()
