from django.test import TestCase
from django.db import IntegrityError
from .models import User


class UserModelTests(TestCase):
    def test_create_owner(self):
        user = User.objects.create_user(
            username="OWN-0001", password="x", role=User.Role.OWNER,
            owner_id="OWN-0001", phone="5550000000",
        )
        self.assertEqual(user.role, "owner")
        self.assertFalse(user.must_change_password)

    def test_owner_id_unique(self):
        User.objects.create_user(username="a", password="x", owner_id="OWN-1", phone="1")
        with self.assertRaises(IntegrityError):
            User.objects.create_user(username="b", password="x", owner_id="OWN-1", phone="2")