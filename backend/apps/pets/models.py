from datetime import date

from django.conf import settings
from django.db import models

from apps.pets.domain.policies import calculate_coverage_end, is_date_within_coverage


class Pet(models.Model):
    """
    Represents a pet registered by a customer.
    Automatically manages the 365-day coverage window calculation.
    """

    id: int

    class Species(models.TextChoices):
        DOG = "DOG", "Dog"
        CAT = "CAT", "Cat"
        OTHER = "OTHER", "Other"

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="pets",
    )
    name = models.CharField(max_length=100)
    species = models.CharField(
        max_length=10,
        choices=Species.choices,
        default=Species.DOG,
    )
    birth_date = models.DateField()
    coverage_start = models.DateField()
    coverage_end = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=["owner", "created_at"]),
        ]
        ordering = ["-created_at"]

    def save(self, *args, **kwargs):
        """Overrides save to calculate the coverage end date automatically."""
        self.coverage_end = calculate_coverage_end(self.coverage_start)
        super().save(*args, **kwargs)

    def is_covered(self, target_date: date) -> bool:
        """Helper to check if a specific date falls within the pet's coverage window."""
        return is_date_within_coverage(
            coverage_start=self.coverage_start,
            coverage_end=self.coverage_end,
            target_date=target_date,
        )

    def __str__(self):
        return f"{self.name} ({self.owner.email})"
