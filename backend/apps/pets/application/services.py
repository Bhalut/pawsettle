from __future__ import annotations

from apps.pets.models import Pet
from apps.users.domain.roles import UserRole
from apps.users.models import User


def create_pet(*, owner: User, **validated_data) -> Pet:
    return Pet.objects.create(owner=owner, **validated_data)


def visible_pets_for_user(user: User):
    queryset = Pet.objects.select_related("owner").order_by("-created_at")
    if user.role in UserRole.STAFF_ROLES:
        return queryset
    return queryset.filter(owner=user)
