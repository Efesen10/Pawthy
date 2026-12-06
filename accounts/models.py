from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    class Role(models.TextChoices):
        VET = "vet", "Veterinarian"
        OWNER = "owner", "Pet Owner"

    role = models.CharField(max_length=10, choices=Role.choices, default=Role.OWNER)
    owner_id = models.CharField(max_length=20, unique=True, null=True, blank=True)
    phone = models.CharField(max_length=20)
    must_change_password = models.BooleanField(default=False)

    @property
    def api_role(self):
        return "VETERINARIAN" if self.role == self.Role.VET else "PET_OWNER"
