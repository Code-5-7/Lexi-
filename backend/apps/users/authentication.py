from django.conf import settings
from django.middleware.csrf import CsrfViewMiddleware
from rest_framework import exceptions
from rest_framework_simplejwt.authentication import JWTAuthentication


class _DummyGetResponse:
    def __call__(self, request):
        return None


_csrf_middleware = CsrfViewMiddleware(_DummyGetResponse())


class CookieJWTAuthentication(JWTAuthentication):
    """Authenticate using HttpOnly access_token cookie (with CSRF check on unsafe methods)."""

    def authenticate(self, request):
        raw_token = request.COOKIES.get(settings.JWT_COOKIE_ACCESS_NAME)
        if raw_token is None:
            return super().authenticate(request)

        validated_token = self.get_validated_token(raw_token)
        if request.method not in ("GET", "HEAD", "OPTIONS", "TRACE"):
            reason = _csrf_middleware.process_view(request, None, (), {})
            if reason is not None:
                raise exceptions.PermissionDenied(f"CSRF Failed: {reason}")

        return self.get_user(validated_token), validated_token


def set_auth_cookies(response, access_token: str, refresh_token: str | None = None) -> None:
    """Attach HttpOnly JWT cookies to the response."""
    access_max_age = int(settings.SIMPLE_JWT["ACCESS_TOKEN_LIFETIME"].total_seconds())
    response.set_cookie(
        key=settings.JWT_COOKIE_ACCESS_NAME,
        value=access_token,
        max_age=access_max_age,
        httponly=True,
        secure=settings.JWT_COOKIE_SECURE,
        samesite=settings.JWT_COOKIE_SAMESITE,
        path="/",
    )
    if refresh_token is not None:
        refresh_max_age = int(
            settings.SIMPLE_JWT["REFRESH_TOKEN_LIFETIME"].total_seconds()
        )
        response.set_cookie(
            key=settings.JWT_COOKIE_REFRESH_NAME,
            value=refresh_token,
            max_age=refresh_max_age,
            httponly=True,
            secure=settings.JWT_COOKIE_SECURE,
            samesite=settings.JWT_COOKIE_SAMESITE,
            path="/",
        )


def clear_auth_cookies(response) -> None:
    """Remove HttpOnly JWT cookies on logout."""
    response.delete_cookie(settings.JWT_COOKIE_ACCESS_NAME, path="/")
    response.delete_cookie(settings.JWT_COOKIE_REFRESH_NAME, path="/")
