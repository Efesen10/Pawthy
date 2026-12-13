from django.db import models


class ClinicContact(models.Model):
    """Single-row table: the clinic's public phone number and message."""

    phone_number = models.CharField(max_length=32, blank=True)
    display_message = models.CharField(max_length=500, blank=True)
