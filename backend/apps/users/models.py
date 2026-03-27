from typing import TYPE_CHECKING, cast

from django.contrib.auth.models import AbstractUser
from django.db import models

from apps.users.domain.roles import UserRole

from .managers import UserManager

if TYPE_CHECKING:
    from apps.claims.models import Claim
    from apps.pets.models import Pet


class User(AbstractUser):
    """
    Custom User model for the Pawsettle platform.

    Uses email as the primary identifier instead of a username and
    implements role-based access control for Customers, Support, and Admins.
    """

    class Role(models.TextChoices):
        """Available roles for users in the system."""
        CUSTOMER = "CUSTOMER", "Customer"
        SUPPORT = "SUPPORT", "Support"
        ADMIN = "ADMIN", "Admin"

    username = None
    email = models.EmailField(
        unique=True,
        verbose_name="Email Address",
        help_text="Primary identifier for the user."
    )
    role = models.CharField(
        max_length=20,
        choices=cast(list[tuple[str, str]], Role.choices),
        default=Role.CUSTOMER.value,
        help_text="Role-based access level for the user."
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    if TYPE_CHECKING:
        id: int
        objects: "UserManager"  # type: ignore[assignment]
        pets: "models.Manager[Pet]"
        claims: "models.Manager[Claim]"
        reviewed_claims: "models.Manager[Claim]"
    else:
        objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    def save(self, *args, **kwargs):
        """Normalize email and save user instance."""
        self.email = self.__class__.objects.normalize_email(self.email).lower()
        super().save(*args, **kwargs)

    @property
    def is_support_or_admin(self) -> bool:
        """Helper to check if user has elevated staff permissions."""
        return self.role in UserRole.STAFF_ROLES

    def __str__(self):
        return self.email
