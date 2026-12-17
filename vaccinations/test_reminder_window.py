import os
from datetime import timedelta

from django.utils import timezone
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from accounts.models import User
from pets.catalogues import CLINIC_TZ
from pets.models import Pet
from vaccinations.services import create_vaccination


class ReminderWindowTests(APITestCase):
    def _owner(self, number):
        owner_id = f"OWN-90000{number}"
        return User.objects.create_user(
            username=owner_id, owner_id=owner_id, email=f"o{number}@example.com",
            phone=f"555900000{number}", password=os.urandom(16).hex(),
            role=User.Role.OWNER,
        )

    def test_seven_day_window_and_owner_isolation(self):
        vet = User.objects.create_user(
            username="vet9@example.com", email="vet9@example.com",
            phone="5559000009", password=os.urandom(16).hex(), role=User.Role.VET,
        )
        today = timezone.localdate(timezone=CLINIC_TZ)
        owners = [self._owner(1), self._owner(2)]
        for owner in owners:
            pet = Pet.objects.create(
                owner=owner, name="Mia", species_code="CAT", sex="FEMALE",
                life_stage="YOUNG_ADULT", birth_date_accuracy="EXACT",
                date_of_birth=today - timedelta(days=900), microchip_status="NO",
            )
            for days in (-1, 0, 7, 8):
                create_vaccination(pet=pet, veterinarian=vet, data={
                    "vaccine_name": f"V{days}",
                    "administration_date": today - timedelta(days=30),
                    "next_due_date": today + timedelta(days=days),
                })
        token = Token.objects.create(user=owners[0])
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token.key}")

        response = self.client.get("/api/v1/vaccination-reminders")

        self.assertEqual(response.status_code, 200)
        body = response.json()
        items = body["items"] if "items" in body else body["results"]
        self.assertEqual(
            sorted(item["due_date"] for item in items),
            [str(today + timedelta(days=d)) for d in (-1, 0, 7)],
        )
