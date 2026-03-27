from typing import TYPE_CHECKING, cast

from rest_framework.permissions import BasePermission

from apps.users.domain.roles import UserRole

if TYPE_CHECKING:
    from apps.users.models import User


class IsCustomer(BasePermission):
    """Permission class for customers only."""

    def has_permission(self, request, view) -> bool:
        user = cast("User", request.user)
        return bool(
            user
            and user.is_authenticated
            and user.role == UserRole.CUSTOMER
        )


class IsSupportOrAdmin(BasePermission):
    """Permission class for staff roles (Support and Admin)."""

    def has_permission(self, request, view) -> bool:
        user = cast("User", request.user)
        return bool(
            user
            and user.is_authenticated
            and user.role in UserRole.STAFF_ROLES
        )


class IsCustomerOrAdmin(BasePermission):
    """Permission class for users who can register pets (Customer and Admin)."""

    def has_permission(self, request, view) -> bool:
        user = cast("User", request.user)
        return bool(
            user
            and user.is_authenticated
            and user.role in UserRole.CREATE_PET_ROLES
        )


class IsOwner(BasePermission):
    """Object-level permission: only the resource owner can access/modify it."""

    def has_object_permission(self, request, view, obj) -> bool:
        user = cast("User", request.user)
        return bool(
            user.is_authenticated
            and getattr(obj, "owner_id", None) == user.id
        )
