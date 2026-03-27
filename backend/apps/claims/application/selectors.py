from __future__ import annotations

from apps.claims.models import Claim
from apps.users.domain.roles import UserRole
from apps.users.models import User


def visible_claims_for_user(user: User):
    queryset = Claim.objects.select_related("owner", "pet", "reviewed_by").order_by("-created_at")
    if user.role in UserRole.STAFF_ROLES:
        return queryset
    return queryset.filter(owner=user)
