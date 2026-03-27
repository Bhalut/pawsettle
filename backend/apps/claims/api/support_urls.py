from django.urls import path

from apps.claims.api.views import (
    ApproveClaimView,
    RejectClaimView,
    SupportClaimDetailView,
    SupportClaimListView,
)

urlpatterns = [
    path("", SupportClaimListView.as_view(), name="support-claim-list"),
    path("<int:pk>/", SupportClaimDetailView.as_view(), name="support-claim-detail"),
    path("<int:pk>/approve/", ApproveClaimView.as_view(), name="support-claim-approve"),
    path("<int:pk>/reject/", RejectClaimView.as_view(), name="support-claim-reject"),
]
