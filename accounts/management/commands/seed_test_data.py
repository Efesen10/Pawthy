import os
from datetime import date, timedelta

from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from accounts.models import User
from pets.models import Observation, Pet

PET_CAT = "11111111-1111-4111-8111-111111111111"
PET_DOG = "22222222-2222-4222-8222-222222222222"


class Command(BaseCommand):
    help = "Load fixed test data. Only runs when APP_ENV=test."

    def add_arguments(self, parser):
        parser.add_argument("--reset", action="store_true", help="Delete ALL data first.")

    def handle(self, *args, **options):
        if os.environ.get("APP_ENV") != "test":
            raise CommandError("Refusing to run: APP_ENV is not 'test'.")
        password = os.environ.get("TEST_PASSWORD")
        if not password:
            raise CommandError("TEST_PASSWORD is not set.")
        if options["reset"]:
            call_command("flush", interactive=False, verbosity=0)
        with transaction.atomic():
            self._seed(password)
        self.stdout.write(self.style.SUCCESS("Test data ready."))

    def _user(self, username, password, **fields):
        user, created = User.objects.get_or_create(username=username, defaults=fields)
        if created:
            user.set_password(password)
            user.save()
        return user

    def _seed(self, password):
        self._user("vet@example.com", password, email="vet@example.com",
                   role=User.Role.VET, phone="5550000001",
                   first_name="Test", last_name="Vet")
        owners = [
            self._user(owner_id, password, owner_id=owner_id, email=email,
                       role=User.Role.OWNER, phone=phone,
                       first_name="Test", last_name=last_name)
            for owner_id, email, phone, last_name in (
                ("OWN-000001", "owner1@example.com", "5550000002", "Owner One"),
                ("OWN-000002", "owner2@example.com", "5550000003", "Owner Two"),
            )
        ]
        pets = (
            (PET_CAT, owners[0], "Mia", "CAT", "FEMALE", date(2023, 5, 10)),
            (PET_DOG, owners[1], "Rex", "DOG", "MALE", date(2022, 3, 15)),
        )
        for pet_id, owner, name, species, sex, born in pets:
            pet, _ = Pet.objects.get_or_create(id=pet_id, defaults={
                "owner": owner, "name": name, "species_code": species, "sex": sex,
                "date_of_birth": born, "life_stage": "YOUNG_ADULT",
                "birth_date_accuracy": "EXACT", "microchip_status": "NO",
            })
            if not pet.health_observations.exists():
                now = timezone.now()
                Observation.objects.create(
                    pet=pet, creator=owner, observed_at=now - timedelta(days=2),
                    observations=[{"category": "DIGESTIVE", "symptom_code": "VOMITING"}],
                    notes="Seed: vomited once.",
                )
                Observation.objects.create(
                    pet=pet, creator=owner, observed_at=now - timedelta(days=1),
                    normal_no_concerns=True,
                )
