import os
from datetime import timedelta

from django.conf import settings
from django.utils import timezone
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from accounts.models import User


class SessionErrorTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="OWN-900001", owner_id="OWN-900001",
            email="session@example.com", phone="5559000001",
            password=os.urandom(16).hex(), role=User.Role.OWNER,
        )
        self.token = Token.objects.create(user=self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {self.token.key}")

    def test_archived_filter_keeps_valid_session(self):
        for flag in ("true", "false", "true"):
            response = self.client.get(f"/api/v1/pets?include_archived={flag}")
            self.assertEqual(response.status_code, 200)

    def test_expired_token_is_reported_as_expired(self):
        old = timezone.now() - timedelta(seconds=settings.TOKEN_LIFETIME_SECONDS + 1)
        Token.objects.filter(pk=self.token.pk).update(created=old)
        response = self.client.get("/api/v1/pets")
        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.json()["code"], "UNAUTHORIZED")
        self.assertEqual(response.json()["detail"], "Token expired.")

    def test_unknown_token_stays_generic(self):
        self.client.credentials(HTTP_AUTHORIZATION="Bearer unknown")
        response = self.client.get("/api/v1/pets")
        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.json()["detail"], "Missing or invalid authentication.")
