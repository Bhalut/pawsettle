from django.urls import path

from apps.claims.api.views import ClaimDetailView, ClaimListCreateView

urlpatterns = [
    path("", ClaimListCreateView.as_view(), name="claim-list"),
    path("<int:pk>/", ClaimDetailView.as_view(), name="claim-detail"),
]
