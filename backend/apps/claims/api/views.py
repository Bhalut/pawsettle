from typing import cast

from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework.exceptions import ValidationError
from rest_framework.generics import GenericAPIView, ListAPIView, ListCreateAPIView, RetrieveAPIView
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.status import HTTP_201_CREATED

from apps.claims.api.serializers import (
    ApproveClaimSerializer,
    ClaimCreateSerializer,
    ClaimSerializer,
    RejectClaimSerializer,
)
from apps.claims.application.services import (
    approve_claim,
    reject_claim,
    submit_claim,
    visible_claim_queryset,
)
from apps.claims.models import Claim
from apps.users.models import User
from core.api.caching import CacheHeaderMixin
from core.api.permissions import IsCustomer, IsSupportOrAdmin
from core.api.serializers import ErrorResponseSerializer


class ClaimFilterMixin:
    default_ordering: str = "-created_at"

    def get_queryset(self):
        user = cast(User, self.request.user)  # type: ignore[attr-defined]
        queryset = visible_claim_queryset(user)
        status_value = self.request.query_params.get("status")  # type: ignore[attr-defined]
        pet_id = self.request.query_params.get("pet_id")  # type: ignore[attr-defined]
        ordering_param = self.request.query_params.get("ordering")  # type: ignore[attr-defined]
        ordering = str(ordering_param) if ordering_param else self.default_ordering

        if status_value:
            if status_value not in Claim.Status.values:
                raise ValidationError(
                    {"status": [f"Invalid. Choose from: {', '.join(Claim.Status.values)}"]}
                )
            queryset = queryset.filter(status=status_value)
        if pet_id:
            queryset = queryset.filter(pet_id=pet_id)
        if ordering.lstrip("-") in {"created_at", "invoice_date", "amount", "status"}:
            queryset = queryset.order_by(ordering)
        return queryset


@extend_schema_view(
    get=extend_schema(
        summary="List claims",
        tags=["Claims"],
        responses={200: ClaimSerializer(many=True)},
    ),
    post=extend_schema(
        summary="Submit a claim",
        tags=["Claims"],
        responses={
            201: ClaimSerializer,
            400: ErrorResponseSerializer,
            409: ErrorResponseSerializer,
        },
    ),
)
class ClaimListCreateView(CacheHeaderMixin, ClaimFilterMixin, ListCreateAPIView):
    serializer_class = ClaimSerializer
    parser_classes = (MultiPartParser, FormParser, JSONParser)
    permission_classes = [IsAuthenticated, IsCustomer]

    default_ordering = "-created_at"

    def get_serializer_class(self):  # type: ignore[override]
        if self.request.method == "POST":
            return ClaimCreateSerializer
        return ClaimSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        idempotency_key = request.headers.get("Idempotency-Key")

        claim = submit_claim(
            actor=cast(User, request.user),  # type: ignore
            pet=serializer.validated_data["pet"],
            invoice=serializer.validated_data["invoice"],
            invoice_date=serializer.validated_data["invoice_date"],
            date_of_event=serializer.validated_data["date_of_event"],
            amount=serializer.validated_data["amount"],
            idempotency_key=idempotency_key,
        )

        response_serializer = ClaimSerializer(claim, context={"request": request})
        headers = {"Location": f"/api/claims/{claim.id}/"}
        return Response(response_serializer.data, status=HTTP_201_CREATED, headers=headers)


@extend_schema_view(
    get=extend_schema(
        summary="Retrieve a claim",
        tags=["Claims"],
        responses={200: ClaimSerializer, 404: ErrorResponseSerializer},
    ),
)
class ClaimDetailView(CacheHeaderMixin, RetrieveAPIView):
    serializer_class = ClaimSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return visible_claim_queryset(cast(User, self.request.user))


@extend_schema_view(
    get=extend_schema(
        summary="List claims for review",
        tags=["Support"],
        responses={200: ClaimSerializer(many=True)},
    ),
)
class SupportClaimListView(CacheHeaderMixin, ClaimFilterMixin, ListAPIView):
    serializer_class = ClaimSerializer
    permission_classes = [IsAuthenticated, IsSupportOrAdmin]

    default_ordering = "created_at"


@extend_schema_view(
    get=extend_schema(
        summary="Retrieve a claim for review",
        tags=["Support"],
        responses={200: ClaimSerializer, 404: ErrorResponseSerializer},
    ),
)
class SupportClaimDetailView(CacheHeaderMixin, RetrieveAPIView):
    serializer_class = ClaimSerializer
    permission_classes = [IsAuthenticated, IsSupportOrAdmin]

    def get_queryset(self):
        return visible_claim_queryset(cast(User, self.request.user))


@extend_schema_view(
    post=extend_schema(
        summary="Approve a claim",
        tags=["Support"],
        responses={
            200: ClaimSerializer,
            400: ErrorResponseSerializer,
            404: ErrorResponseSerializer,
            409: ErrorResponseSerializer,
        },
    ),
)
class ApproveClaimView(CacheHeaderMixin, GenericAPIView):
    serializer_class = ApproveClaimSerializer
    permission_classes = [IsAuthenticated, IsSupportOrAdmin]

    def post(self, request, pk: int):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        claim = approve_claim(
            actor=cast(User, request.user),
            claim_id=pk,
            review_notes=serializer.validated_data["review_notes"],  # type: ignore
        )
        return Response(ClaimSerializer(claim, context={"request": request}).data)


@extend_schema_view(
    post=extend_schema(
        summary="Reject a claim",
        tags=["Support"],
        responses={
            200: ClaimSerializer,
            400: ErrorResponseSerializer,
            404: ErrorResponseSerializer,
            409: ErrorResponseSerializer,
        },
    ),
)
class RejectClaimView(CacheHeaderMixin, GenericAPIView):
    serializer_class = RejectClaimSerializer
    permission_classes = [IsAuthenticated, IsSupportOrAdmin]

    def post(self, request, pk: int):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        claim = reject_claim(
            actor=cast(User, request.user),
            claim_id=pk,
            review_notes=serializer.validated_data["review_notes"],  # type: ignore
        )
        return Response(ClaimSerializer(claim, context={"request": request}).data)
