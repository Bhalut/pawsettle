from __future__ import annotations

from apps.users.models import User


def register_user(**validated_data) -> User:
    return User.objects.create_user(**validated_data)
