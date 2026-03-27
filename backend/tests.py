from apps.claims.tests import ClaimApiTests
from apps.pets.tests import PetApiTests
from apps.users.tests import AuthenticationApiTests

__all__ = [
    "AuthenticationApiTests",
    "PetApiTests",
    "ClaimApiTests",
]
