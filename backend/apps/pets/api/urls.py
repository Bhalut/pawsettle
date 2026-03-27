from django.urls import path

from apps.pets.api.views import PetDetailView, PetListCreateView

urlpatterns = [
    path("", PetListCreateView.as_view(), name="pet-list"),
    path("<int:pk>/", PetDetailView.as_view(), name="pet-detail"),
]
