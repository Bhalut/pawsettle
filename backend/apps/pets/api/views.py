from __future__ import annotations

from typing import cast

from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import generics
from rest_framework.exceptions import ValidationError as DRFValidationError
from rest_framework.permissions import IsAuthenticated

from apps.pets.api.serializers import PetSerializer
from apps.pets.application.services import create_pet, visible_pets_for_user
from apps.users.models import User
from core.api.caching import CacheHeaderMixin
from core.api.permissions import IsCustomerOrAdmin, IsOwner
from core.api.serializers import ErrorResponseSerializer


@extend_schema_view(
    get=extend_schema(
        summary="List pets",
        tags=["Pets"],
        responses={200: PetSerializer(many=True)},
    ),
    post=extend_schema(
        summary="Create a pet",
        tags=["Pets"],
        responses={201: PetSerializer, 400: ErrorResponseSerializer},
    ),
)
class PetListCreateView(CacheHeaderMixin, generics.ListCreateAPIView):
    serializer_class = PetSerializer

    def get_permissions(self):
        if self.request.method == "POST":
            return [IsAuthenticated(), IsCustomerOrAdmin()]
        return [IsAuthenticated()]

    def get_queryset(self):
        return visible_pets_for_user(cast(User, self.request.user))

    def perform_create(self, serializer):
        pet = create_pet(owner=cast(User, self.request.user), **serializer.validated_data)
        serializer.instance = pet

    def get_success_headers(self, data):
        return {"Location": f"/api/pets/{data['id']}/"}


@extend_schema_view(
    get=extend_schema(
        summary="Retrieve a pet",
        tags=["Pets"],
        responses={200: PetSerializer, 404: ErrorResponseSerializer},
    ),
    put=extend_schema(
        summary="Update a pet",
        tags=["Pets"],
        responses={200: PetSerializer, 400: ErrorResponseSerializer, 404: ErrorResponseSerializer},
    ),
    patch=extend_schema(
        summary="Partially update a pet",
        tags=["Pets"],
        responses={200: PetSerializer, 400: ErrorResponseSerializer, 404: ErrorResponseSerializer},
    ),
    delete=extend_schema(
        summary="Delete a pet",
        tags=["Pets"],
        responses={204: None, 400: ErrorResponseSerializer, 404: ErrorResponseSerializer},
    ),
)
class PetDetailView(CacheHeaderMixin, generics.RetrieveUpdateDestroyAPIView):
    serializer_class = PetSerializer

    def get_permissions(self):
        if self.request.method in ("PUT", "PATCH", "DELETE"):
            return [IsAuthenticated(), IsOwner()]
        return [IsAuthenticated()]

    def get_queryset(self):
        return visible_pets_for_user(cast(User, self.request.user))

    def perform_destroy(self, instance):
        if instance.claims.exists():
            raise DRFValidationError(
                {"detail": "Cannot delete a pet that has associated claims."}
            )
        instance.delete()
