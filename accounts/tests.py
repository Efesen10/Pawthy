from django.core.management import call_command
from django.db import IntegrityError
from django.test import TestCase
from rest_framework.test import APITestCase

from .models import User


class UserModelTests(TestCase):
    def test_create_owner(self):
        user = User.objects.create_user(
            username="OWN-0001",
            password="x",
            role=User.Role.OWNER,
            owner_id="OWN-0001",
            phone="5550000000",
        )
        self.assertEqual(user.role, "owner")
        self.assertFalse(user.must_change_password)

    def test_owner_id_unique(self):
        User.objects.create_user(username="a", password="x", owner_id="OWN-1", phone="1")
        with self.assertRaises(IntegrityError):
            User.objects.create_user(username="b", password="x", owner_id="OWN-1", phone="2")


class AccountFlowTests(APITestCase):
    VET_PASSWORD = "VetPass-4821-xy"
    NEW_PASSWORD = "Str0ng-Pass-9271"

    def setUp(self):
        self.vet = User.objects.create_user(
            username="vet1",
            password=self.VET_PASSWORD,
            role=User.Role.VET,
            phone="5550000001",
        )

    def login(self, login_id, password):
        return self.client.post(
            "/api/auth/login/",
            {"login_id": login_id, "password": password},
            format="json",
        )

    def authenticate(self, token):
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    def create_owner_as_vet(self, name="Test Owner", phone="5551112233"):
        self.authenticate(self.login("vet1", self.VET_PASSWORD).data["token"])
        response = self.client.post(
            "/api/owners/", {"full_name": name, "phone": phone}, format="json"
        )
        self.client.credentials()
        return response

    def test_vet_creates_owner_with_temporary_password(self):
        response = self.create_owner_as_vet()
        self.assertEqual(response.status_code, 201)
        self.assertTrue(response.data["owner_id"].startswith("OWN-"))
        user = User.objects.get(owner_id=response.data["owner_id"])
        self.assertTrue(user.must_change_password)
        self.assertNotEqual(user.password, response.data["temporary_password"])
        self.assertTrue(user.check_password(response.data["temporary_password"]))

    def test_owner_ids_are_unique_and_not_derived_from_phone(self):
        first = self.create_owner_as_vet(phone="5551112233")
        second = self.create_owner_as_vet(phone="5551112233")
        self.assertNotEqual(first.data["owner_id"], second.data["owner_id"])
        self.assertNotIn("5551112233", first.data["owner_id"])

    def test_phone_is_mandatory(self):
        self.authenticate(self.login("vet1", self.VET_PASSWORD).data["token"])
        response = self.client.post("/api/owners/", {"full_name": "No Phone"}, format="json")
        self.assertEqual(response.status_code, 400)

    def test_invalid_phone_is_rejected(self):
        response = self.create_owner_as_vet(phone="abc")
        self.assertEqual(response.status_code, 400)

    def test_anonymous_cannot_create_owner(self):
        response = self.client.post(
            "/api/owners/", {"full_name": "X Y", "phone": "5551112233"}, format="json"
        )
        self.assertEqual(response.status_code, 401)

    def test_owner_cannot_create_owner(self):
        created = self.create_owner_as_vet()
        login = self.login(created.data["owner_id"], created.data["temporary_password"])
        self.authenticate(login.data["token"])
        response = self.client.post(
            "/api/owners/", {"full_name": "X Y", "phone": "5551112233"}, format="json"
        )
        self.assertEqual(response.status_code, 403)

    def test_first_login_requires_password_change(self):
        created = self.create_owner_as_vet()
        login = self.login(created.data["owner_id"], created.data["temporary_password"])
        self.assertEqual(login.status_code, 200)
        self.assertTrue(login.data["must_change_password"])
        self.assertEqual(login.data["role"], "owner")

    def test_temporary_password_blocks_protected_endpoints(self):
        self.vet.must_change_password = True
        self.vet.save()
        self.authenticate(self.login("vet1", self.VET_PASSWORD).data["token"])
        response = self.client.post(
            "/api/owners/", {"full_name": "X Y", "phone": "5551112233"}, format="json"
        )
        self.assertEqual(response.status_code, 403)

    def test_change_password_unlocks_account(self):
        created = self.create_owner_as_vet()
        owner_id = created.data["owner_id"]
        temp = created.data["temporary_password"]
        self.authenticate(self.login(owner_id, temp).data["token"])
        response = self.client.post(
            "/api/auth/change-password/",
            {"old_password": temp, "new_password": self.NEW_PASSWORD},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.client.credentials()
        self.assertEqual(self.login(owner_id, temp).status_code, 401)
        relogin = self.login(owner_id, self.NEW_PASSWORD)
        self.assertEqual(relogin.status_code, 200)
        self.assertFalse(relogin.data["must_change_password"])

    def test_change_password_rejects_wrong_old_password(self):
        created = self.create_owner_as_vet()
        token = self.login(
            created.data["owner_id"], created.data["temporary_password"]
        ).data["token"]
        self.authenticate(token)
        response = self.client.post(
            "/api/auth/change-password/",
            {"old_password": "wrong", "new_password": self.NEW_PASSWORD},
            format="json",
        )
        self.assertEqual(response.status_code, 400)

    def test_change_password_rejects_weak_password(self):
        created = self.create_owner_as_vet()
        temp = created.data["temporary_password"]
        self.authenticate(self.login(created.data["owner_id"], temp).data["token"])
        response = self.client.post(
            "/api/auth/change-password/",
            {"old_password": temp, "new_password": "12345678"},
            format="json",
        )
        self.assertEqual(response.status_code, 400)

    def test_invalid_credentials(self):
        self.assertEqual(self.login("vet1", "wrong-password").status_code, 401)

    def test_logout_invalidates_token(self):
        token = self.login("vet1", self.VET_PASSWORD).data["token"]
        self.authenticate(token)
        self.assertEqual(self.client.post("/api/auth/logout/").status_code, 204)
        response = self.client.post(
            "/api/owners/", {"full_name": "X Y", "phone": "5551112233"}, format="json"
        )
        self.assertEqual(response.status_code, 401)

    def test_create_vet_command(self):
        call_command("create_vet", "vet2", "--password", "VetPass-9911-ab")
        user = User.objects.get(username="vet2")
        self.assertEqual(user.role, "vet")
