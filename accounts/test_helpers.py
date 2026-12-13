from datetime import date

from django.core.cache import cache
from django.utils import timezone

from accounts.models import User
from accounts.services import create_owner
from pets.catalogues import CLINIC_TZ
from pets.models import Pet

API = "/api/v1"
VET_EMAIL = "vet@example.com"
VET_PASSWORD = "VetPass-4821-xy"
OWNER_PASSWORD = "Str0ng-Pass-9271"


class ApiHelpers:
    """Shared fixtures for API tests: one veterinarian, two owners, one pet."""

    def setup_clinic(self):
        cache.clear()
        self.today = timezone.localdate(timezone=CLINIC_TZ)
        self.vet = User.objects.create_user(
            username=VET_EMAIL,
            email=VET_EMAIL,
            password=VET_PASSWORD,
            role=User.Role.VET,
            phone="",
        )
        self.owner, self.owner_temp = create_owner(
            full_name="Ayse Demir", phone_number="5551110001"
        )
        self.other_owner, self.other_temp = create_owner(
            full_name="Mehmet Kaya", phone_number="5551110002"
        )
        self.pet = self.make_pet(self.owner, "Luna")
        self.vet_token = self.login(email=VET_EMAIL, password=VET_PASSWORD).data[
            "access_token"
        ]

    def login(self, **payload):
        self.client.credentials()
        return self.client.post(f"{API}/auth/login", payload, format="json")

    def make_pet(self, owner, name):
        return Pet.objects.create(
            owner=owner,
            name=name,
            species_code="CAT",
            date_of_birth=date(2024, 1, 1),
            sex="FEMALE",
            life_stage="YOUNG_ADULT",
            birth_date_accuracy="ESTIMATED",
            microchip_status="NO",
        )

    def owner_token(self, user, temp):
        first = self.login(owner_id=user.owner_id, password=temp).data["access_token"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {first}")
        response = self.client.post(
            f"{API}/auth/change-password",
            {
                "current_password": temp,
                "new_password": OWNER_PASSWORD,
                "new_password_confirmation": OWNER_PASSWORD,
            },
            format="json",
        )
        self.assertEqual(response.status_code, 204)
        return self.login(owner_id=user.owner_id, password=OWNER_PASSWORD).data[
            "access_token"
        ]

    def call(self, method, path, token=None, payload=None):
        if token:
            self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        else:
            self.client.credentials()
        url = f"{API}{path}"
        if method == "get":
            return self.client.get(url, payload)
        return getattr(self.client, method)(url, payload, format="json")

    def assert_problem(self, response, status_code, code):
        self.assertEqual(response.status_code, status_code)
        self.assertEqual(response.data["code"], code)
        self.assertTrue(response["Content-Type"].startswith("application/problem+json"))

    def error_fields(self, response):
        return {e["field"] for e in response.data["errors"]}

    def error_codes(self, response):
        return {e["code"] for e in response.data["errors"]}
