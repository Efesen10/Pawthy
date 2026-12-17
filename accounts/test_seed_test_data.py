import os
from unittest.mock import patch

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase

from accounts.models import User
from pets.models import Observation, Pet
from pets.serializers import ObservationSerializer


class SeedTestDataTests(TestCase):
    def test_refuses_outside_test_environment(self):
        with patch.dict(os.environ, {"APP_ENV": "dev"}):
            with self.assertRaises(CommandError):
                call_command("seed_test_data")
        self.assertFalse(User.objects.exists())

    def test_requires_password(self):
        with patch.dict(os.environ, {"APP_ENV": "test", "TEST_PASSWORD": ""}):
            with self.assertRaises(CommandError):
                call_command("seed_test_data")

    def test_seed_is_repeatable(self):
        env = {"APP_ENV": "test", "TEST_PASSWORD": os.urandom(16).hex()}
        with patch.dict(os.environ, env):
            call_command("seed_test_data", verbosity=0)
            call_command("seed_test_data", verbosity=0)
        self.assertEqual(User.objects.count(), 3)
        self.assertEqual(Pet.objects.count(), 2)
        self.assertEqual(Observation.objects.count(), 4)
        data = ObservationSerializer(Observation.objects.all(), many=True).data
        self.assertEqual(len(data), 4)
