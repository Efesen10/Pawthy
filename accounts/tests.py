from datetime import timedelta

from django.core.cache import cache
from django.core.management import call_command
from django.db import IntegrityError
from django.test import TestCase, override_settings
from django.utils import timezone
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from .models import User
from .services import create_owner

API = "/api/v1"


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
        self.assertEqual(user.api_role, "PET_OWNER")
        self.assertFalse(user.must_change_password)

    def test_owner_id_unique(self):
        User.objects.create_user(username="a", password="x", owner_id="OWN-1", phone="1")
        with self.assertRaises(IntegrityError):
            User.objects.create_user(username="b", password="x", owner_id="OWN-1", phone="2")


class ApiTestCase(APITestCase):
    VET_EMAIL = "vet@example.com"
    VET_PASSWORD = "VetPass-4821-xy"
    NEW_PASSWORD = "Str0ng-Pass-9271"

    def setUp(self):
        cache.clear()
        self.vet = User.objects.create_user(
            username=self.VET_EMAIL,
            email=self.VET_EMAIL,
            password=self.VET_PASSWORD,
            role=User.Role.VET,
            phone="",
        )

    # helpers
    def login(self, **payload):
        return self.client.post(f"{API}/auth/login", payload, format="json")

    def authenticate(self, token):
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    def vet_token(self):
        return self.login(email=self.VET_EMAIL, password=self.VET_PASSWORD).data["access_token"]

    def create_owner_as_vet(self, **overrides):
        payload = {"full_name": "Test Owner", "phone_number": "5551112233"}
        payload.update(overrides)
        self.authenticate(self.vet_token())
        response = self.client.post(f"{API}/pet-owners", payload, format="json")
        self.client.credentials()
        return response

    def change_password(self, token, **payload):
        self.authenticate(token)
        response = self.client.post(f"{API}/auth/change-password", payload, format="json")
        self.client.credentials()
        return response

    def activate_owner(self, created):
        owner_id = created.data["owner"]["id"]
        temp = created.data["temporary_password"]
        token = self.login(owner_id=owner_id, password=temp).data["access_token"]
        response = self.change_password(
            token,
            current_password=temp,
            new_password=self.NEW_PASSWORD,
            new_password_confirmation=self.NEW_PASSWORD,
        )
        self.assertEqual(response.status_code, 204)
        return self.login(owner_id=owner_id, password=self.NEW_PASSWORD).data["access_token"]

    def assert_problem(self, response, status_code, code):
        self.assertEqual(response.status_code, status_code)
        self.assertEqual(response.data["code"], code)
        self.assertTrue(response["Content-Type"].startswith("application/problem+json"))


class AuthTests(ApiTestCase):
    def test_vet_login_with_email(self):
        response = self.login(email=self.VET_EMAIL, password=self.VET_PASSWORD)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["role"], "VETERINARIAN")
        self.assertFalse(response.data["must_change_password"])
        self.assertEqual(response.data["expires_in"], 3600)
        self.assertTrue(response.data["access_token"])

    def test_vet_login_email_is_case_insensitive(self):
        response = self.login(email="VET@Example.com", password=self.VET_PASSWORD)
        self.assertEqual(response.status_code, 200)

    def test_owner_first_login(self):
        created = self.create_owner_as_vet()
        response = self.login(
            owner_id=created.data["owner"]["id"],
            password=created.data["temporary_password"],
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["role"], "PET_OWNER")
        self.assertTrue(response.data["must_change_password"])

    def test_login_requires_exactly_one_identifier(self):
        both = self.login(owner_id="OWN-1", email="a@example.com", password="x")
        self.assert_problem(both, 422, "VALIDATION_ERROR")
        neither = self.login(password="x")
        self.assert_problem(neither, 422, "VALIDATION_ERROR")

    def test_owner_cannot_login_with_contact_email(self):
        created = self.create_owner_as_vet(email="owner@example.com")
        response = self.login(
            email="owner@example.com", password=created.data["temporary_password"]
        )
        self.assert_problem(response, 401, "UNAUTHORIZED")

    def test_invalid_credentials_return_same_failure(self):
        wrong = self.login(email=self.VET_EMAIL, password="wrong")
        unknown = self.login(owner_id="OWN-999999", password="wrong")
        self.assert_problem(wrong, 401, "UNAUTHORIZED")
        self.assert_problem(unknown, 401, "UNAUTHORIZED")
        self.assertEqual(wrong.data, unknown.data)

    @override_settings(LOGIN_MAX_FAILURES=3)
    def test_login_lockout_after_repeated_failures(self):
        for _ in range(3):
            response = self.login(email=self.VET_EMAIL, password="wrong")
            self.assertEqual(response.status_code, 401)
        locked = self.login(email=self.VET_EMAIL, password=self.VET_PASSWORD)
        self.assert_problem(locked, 429, "TOO_MANY_REQUESTS")
        self.assertIn("Retry-After", locked)

    def test_token_expires(self):
        token = self.vet_token()
        Token.objects.filter(key=token).update(
            created=timezone.now() - timedelta(seconds=3601)
        )
        self.authenticate(token)
        response = self.client.get(f"{API}/pet-owners")
        self.assert_problem(response, 401, "UNAUTHORIZED")

    def test_logout_invalidates_token(self):
        token = self.vet_token()
        self.authenticate(token)
        self.assertEqual(
            self.client.post(f"{API}/auth/logout", {}, format="json").status_code, 204
        )
        response = self.client.get(f"{API}/pet-owners")
        self.assert_problem(response, 401, "UNAUTHORIZED")

    def test_logout_allowed_with_temporary_password(self):
        created = self.create_owner_as_vet()
        token = self.login(
            owner_id=created.data["owner"]["id"],
            password=created.data["temporary_password"],
        ).data["access_token"]
        self.authenticate(token)
        response = self.client.post(f"{API}/auth/logout", {}, format="json")
        self.assertEqual(response.status_code, 204)


class OwnerAccountTests(ApiTestCase):
    def test_vet_creates_owner(self):
        response = self.create_owner_as_vet(email="owner@example.com")
        self.assertEqual(response.status_code, 201)
        owner = response.data["owner"]
        self.assertTrue(owner["id"].startswith("OWN-"))
        self.assertEqual(owner["full_name"], "Test Owner")
        self.assertEqual(owner["phone_number"], "5551112233")
        self.assertEqual(owner["email"], "owner@example.com")
        self.assertTrue(response.data["shown_once"])
        user = User.objects.get(owner_id=owner["id"])
        self.assertTrue(user.must_change_password)
        self.assertNotEqual(user.password, response.data["temporary_password"])
        self.assertTrue(user.check_password(response.data["temporary_password"]))

    def test_email_is_optional(self):
        response = self.create_owner_as_vet()
        self.assertEqual(response.status_code, 201)
        self.assertNotIn("email", response.data["owner"])

    def test_owner_ids_unique_and_not_derived_from_phone(self):
        first = self.create_owner_as_vet(phone_number="5551112233")
        second = self.create_owner_as_vet(phone_number="5551112233")
        self.assertNotEqual(first.data["owner"]["id"], second.data["owner"]["id"])
        self.assertNotIn("5551112233", first.data["owner"]["id"])

    def test_phone_number_required(self):
        self.authenticate(self.vet_token())
        response = self.client.post(
            f"{API}/pet-owners", {"full_name": "No Phone"}, format="json"
        )
        self.assert_problem(response, 422, "VALIDATION_ERROR")
        fields = {e["field"] for e in response.data["errors"]}
        self.assertIn("phone_number", fields)

    def test_invalid_phone_rejected(self):
        response = self.create_owner_as_vet(phone_number="abc")
        self.assert_problem(response, 422, "VALIDATION_ERROR")

    def test_phone_is_normalized(self):
        response = self.create_owner_as_vet(phone_number="+90 555 123-45 67")
        self.assertEqual(response.data["owner"]["phone_number"], "+905551234567")

    def test_unknown_field_rejected(self):
        response = self.create_owner_as_vet(role="vet")
        self.assert_problem(response, 422, "VALIDATION_ERROR")

    def test_duplicate_email_conflict(self):
        self.create_owner_as_vet(email="owner@example.com")
        response = self.create_owner_as_vet(email="OWNER@example.com")
        self.assert_problem(response, 409, "EMAIL_ALREADY_EXISTS")

    def test_anonymous_cannot_create_owner(self):
        response = self.client.post(
            f"{API}/pet-owners",
            {"full_name": "X Y", "phone_number": "5551112233"},
            format="json",
        )
        self.assert_problem(response, 401, "UNAUTHORIZED")

    def test_owner_cannot_create_owner(self):
        token = self.activate_owner(self.create_owner_as_vet())
        self.authenticate(token)
        response = self.client.post(
            f"{API}/pet-owners",
            {"full_name": "X Y", "phone_number": "5551112233"},
            format="json",
        )
        self.assert_problem(response, 403, "FORBIDDEN")

    def test_temporary_password_blocks_protected_endpoints(self):
        created = self.create_owner_as_vet()
        token = self.login(
            owner_id=created.data["owner"]["id"],
            password=created.data["temporary_password"],
        ).data["access_token"]
        self.authenticate(token)
        response = self.client.get(f"{API}/pet-owners")
        self.assert_problem(response, 403, "PASSWORD_CHANGE_REQUIRED")

    def test_list_owners_paginates(self):
        for i in range(3):
            create_owner(full_name=f"Owner {i}", phone_number=f"55511122{i}0")
        self.authenticate(self.vet_token())
        first = self.client.get(f"{API}/pet-owners", {"limit": 2})
        self.assertEqual(first.status_code, 200)
        self.assertEqual(len(first.data["items"]), 2)
        self.assertIsNotNone(first.data["next_cursor"])
        second = self.client.get(
            f"{API}/pet-owners", {"limit": 2, "cursor": first.data["next_cursor"]}
        )
        self.assertEqual(len(second.data["items"]), 1)
        self.assertIsNone(second.data["next_cursor"])

    def test_list_owners_search(self):
        user, _ = create_owner(full_name="Ayse Demir", phone_number="5551110001")
        create_owner(full_name="Mehmet Kaya", phone_number="5551110002")
        self.authenticate(self.vet_token())
        by_id = self.client.get(f"{API}/pet-owners", {"q": user.owner_id})
        self.assertEqual([i["id"] for i in by_id.data["items"]], [user.owner_id])
        by_name = self.client.get(f"{API}/pet-owners", {"q": "ayse demir"})
        self.assertEqual([i["id"] for i in by_name.data["items"]], [user.owner_id])

    def test_list_owners_bad_limit(self):
        self.authenticate(self.vet_token())
        for bad in ("abc", "0", "1000"):
            response = self.client.get(f"{API}/pet-owners", {"limit": bad})
            self.assert_problem(response, 400, "BAD_REQUEST")

    def test_list_forbidden_for_owner(self):
        token = self.activate_owner(self.create_owner_as_vet())
        self.authenticate(token)
        response = self.client.get(f"{API}/pet-owners")
        self.assert_problem(response, 403, "FORBIDDEN")

    def test_get_owner_and_not_found(self):
        user, _ = create_owner(full_name="Ayse Demir", phone_number="5551110001")
        self.authenticate(self.vet_token())
        found = self.client.get(f"{API}/pet-owners/{user.owner_id}")
        self.assertEqual(found.status_code, 200)
        self.assertEqual(found.data["id"], user.owner_id)
        missing = self.client.get(f"{API}/pet-owners/OWN-000000")
        self.assert_problem(missing, 404, "NOT_FOUND")

    def test_reset_temporary_password(self):
        created = self.create_owner_as_vet()
        owner_id = created.data["owner"]["id"]
        old_temp = created.data["temporary_password"]
        self.authenticate(self.vet_token())
        response = self.client.post(
            f"{API}/pet-owners/{owner_id}/temporary-password", {}, format="json"
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data["shown_once"])
        new_temp = response.data["temporary_password"]
        self.assertNotEqual(new_temp, old_temp)
        self.client.credentials()
        self.assert_problem(
            self.login(owner_id=owner_id, password=old_temp), 401, "UNAUTHORIZED"
        )
        relogin = self.login(owner_id=owner_id, password=new_temp)
        self.assertEqual(relogin.status_code, 200)
        self.assertTrue(relogin.data["must_change_password"])

    def test_reset_unknown_owner(self):
        self.authenticate(self.vet_token())
        response = self.client.post(
            f"{API}/pet-owners/OWN-000000/temporary-password", {}, format="json"
        )
        self.assert_problem(response, 404, "NOT_FOUND")


class PasswordTests(ApiTestCase):
    def owner_with_temp_token(self):
        created = self.create_owner_as_vet()
        owner_id = created.data["owner"]["id"]
        temp = created.data["temporary_password"]
        token = self.login(owner_id=owner_id, password=temp).data["access_token"]
        return owner_id, temp, token

    def test_change_password_flow(self):
        owner_id, temp, token = self.owner_with_temp_token()
        response = self.change_password(
            token,
            current_password=temp,
            new_password=self.NEW_PASSWORD,
            new_password_confirmation=self.NEW_PASSWORD,
        )
        self.assertEqual(response.status_code, 204)
        # pre-change token is no longer valid
        self.authenticate(token)
        stale = self.client.post(f"{API}/auth/logout", {}, format="json")
        self.assert_problem(stale, 401, "UNAUTHORIZED")
        self.client.credentials()
        self.assert_problem(
            self.login(owner_id=owner_id, password=temp), 401, "UNAUTHORIZED"
        )
        relogin = self.login(owner_id=owner_id, password=self.NEW_PASSWORD)
        self.assertEqual(relogin.status_code, 200)
        self.assertFalse(relogin.data["must_change_password"])

    def test_confirmation_mismatch(self):
        _, temp, token = self.owner_with_temp_token()
        response = self.change_password(
            token,
            current_password=temp,
            new_password=self.NEW_PASSWORD,
            new_password_confirmation="different",
        )
        self.assert_problem(response, 422, "VALIDATION_ERROR")

    def test_wrong_current_password(self):
        _, _, token = self.owner_with_temp_token()
        response = self.change_password(
            token,
            current_password="wrong",
            new_password=self.NEW_PASSWORD,
            new_password_confirmation=self.NEW_PASSWORD,
        )
        self.assert_problem(response, 422, "VALIDATION_ERROR")

    def test_weak_password_rejected(self):
        _, temp, token = self.owner_with_temp_token()
        response = self.change_password(
            token,
            current_password=temp,
            new_password="12345678",
            new_password_confirmation="12345678",
        )
        self.assert_problem(response, 422, "VALIDATION_ERROR")

    def test_same_password_rejected(self):
        _, temp, token = self.owner_with_temp_token()
        response = self.change_password(
            token,
            current_password=temp,
            new_password=temp,
            new_password_confirmation=temp,
        )
        self.assert_problem(response, 422, "VALIDATION_ERROR")


class CommandTests(TestCase):
    def test_create_vet_command(self):
        call_command("create_vet", "doc@example.com", "--password", "VetPass-9911-ab")
        user = User.objects.get(email="doc@example.com")
        self.assertEqual(user.role, "vet")
        self.assertEqual(user.api_role, "VETERINARIAN")
