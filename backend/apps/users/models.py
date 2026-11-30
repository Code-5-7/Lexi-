from django.contrib.auth.models import (
    AbstractBaseUser,
    BaseUserManager,
    PermissionsMixin,
)
from django.db import models
from apps.common.models import TimeStampedModel


class UserRole(models.TextChoices):
    LEARNER = "learner", "Learner"
    GUARDIAN = "guardian", "Parent / Guardian"
    EDUCATOR = "educator", "Educator"
    ADMIN = "admin", "Administrator"


class LanguageChoice(models.TextChoices):
    EN = "en", "English"
    SW = "sw", "Kiswahili"


class UserManager(BaseUserManager):
    """Custom manager supporting username-first accounts (email optional for learners)."""

    def create_user(
        self,
        username: str,
        password: str | None = None,
        email: str | None = None,
        **extra_fields,
    ):
        if not username:
            raise ValueError("A username is required.")
        normalized_email = self.normalize_email(email).strip() if email else None
        if normalized_email == "":
            normalized_email = None

        user = self.model(
            username=username.strip(),
            email=normalized_email,
            **extra_fields,
        )
        user.set_password(password)
        user.full_clean(exclude=["password"])
        user.save(using=self._db)
        return user

    def create_superuser(
        self,
        username: str,
        password: str | None = None,
        email: str | None = None,
        **extra_fields,
    ):
        extra_fields.setdefault("role", UserRole.ADMIN)
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")

        return self.create_user(
            username=username, password=password, email=email, **extra_fields
        )


class User(AbstractBaseUser, PermissionsMixin, TimeStampedModel):
    """Custom user model supporting learners without independent email addresses."""

    username = models.CharField(max_length=150, unique=True, db_index=True)
    email = models.EmailField(unique=True, null=True, blank=True)
    role = models.CharField(
        max_length=20,
        choices=UserRole.choices,
        default=UserRole.LEARNER,
        db_index=True,
    )
    display_name = models.CharField(max_length=120, blank=True)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    date_joined = models.DateTimeField(auto_now_add=True)

    objects = UserManager()

    USERNAME_FIELD = "username"
    REQUIRED_FIELDS: list[str] = []

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["role", "is_active"]),
        ]

    def clean(self) -> None:
        super().clean()
        if self.email is not None:
            cleaned = self.email.strip()
            self.email = cleaned if cleaned else None

    def __str__(self) -> str:
        return f"{self.username} ({self.role})"


class UserPreferences(TimeStampedModel):
    """Accessibility and UI preferences for a user."""

    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name="preferences"
    )
    preferred_language = models.CharField(
        max_length=10,
        choices=LanguageChoice.choices,
        default=LanguageChoice.EN,
    )
    high_contrast = models.BooleanField(default=False)
    reduced_motion = models.BooleanField(default=True)

    class Meta:
        verbose_name_plural = "User preferences"

    def __str__(self) -> str:
        return f"Preferences for {self.user.username}"
