from drf_spectacular.utils import extend_schema
from rest_framework import serializers, status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView


class HealthCheckSerializer(serializers.Serializer):
    status = serializers.CharField()
    service = serializers.CharField()
    version = serializers.CharField()


class HealthCheckView(APIView):
    """Public health check endpoint for LexiBridge API."""

    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        responses={200: HealthCheckSerializer},
        summary="API Health Check",
        tags=["System"],
    )
    def get(self, request):
        return Response(
            {
                "status": "healthy",
                "service": "LexiBridge API",
                "version": "1.0.0",
            },
            status=status.HTTP_200_OK,
        )
