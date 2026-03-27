from __future__ import annotations

from typing import cast

from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import generics, permissions

from apps.users.api.serializers import RegisterSerializer, UserSerializer
from apps.users.models import User
from core.api.caching import CacheHeaderMixin
from core.api.serializers import ErrorResponseSerializer


@extend_schema_view(
    post=extend_schema(
        summary="Register a new user",
        tags=["Auth"],
        responses={201: RegisterSerializer, 400: ErrorResponseSerializer},
    ),
)
class RegisterView(CacheHeaderMixin, generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = (permissions.AllowAny,)

    def get_success_headers(self, data):
        return {"Location": "/api/auth/me/"}


@extend_schema_view(
    get=extend_schema(
        summary="Get current user profile",
        tags=["Auth"],
        responses={200: UserSerializer, 401: ErrorResponseSerializer},
    ),
)
class MeView(CacheHeaderMixin, generics.RetrieveAPIView):
    serializer_class = UserSerializer

    def get_object(self) -> User:
        return cast(User, self.request.user)
