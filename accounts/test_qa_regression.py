from unittest.mock import patch

from django.test import SimpleTestCase, TestCase

from accounts.models import User
from accounts.services import (
    create_owner,
    generate_temporary_password,
)
from accounts.tests import ApiTestCase


class TemporaryPasswordUnitTests(SimpleTestCase):

    def test_default_password_length(self):
        password = generate_temporary_password()
        self.assertEqual(len(password), 12)

    def test_custom_password_length(self):
        password = generate_temporary_password(length=20)
        self.assertEqual(len(password), 20)

    @patch("accounts.services.secrets.choice", return_value="A")
    def test_password_uses_secure_generator(self, mock_choice):
        password = generate_temporary_password(length=12)

        self.assertEqual(password, "A" * 12)
        self.assertEqual(mock_choice.call_count, 12)


class OwnerPersistenceTests(TestCase):

    def test_distinct_and_stable_owner_ids(self):
        first, _ = create_owner(
            full_name="Synthetic Owner A",
            phone_number="5551110001",
        )
        second, _ = create_owner(
            full_name="Synthetic Owner B",
            phone_number="5551110002",
        )

        first_id = first.owner_id
        second_id = second.owner_id

        self.assertNotEqual(first_id, second_id)

        first.refresh_from_db()
        second.refresh_from_db()

        self.assertEqual(first.owner_id, first_id)
        self.assertEqual(second.owner_id, second_id)

        self.assertEqual(
            User.objects.filter(role=User.Role.OWNER).count(),
            2,
        )

    def test_temporary_password_is_not_stored_as_plaintext(self):
        owner, password = create_owner(
            full_name="Synthetic Owner",
            phone_number="5551110003",
        )

        owner.refresh_from_db()

        self.assertNotEqual(owner.password, password)
        self.assertTrue(owner.check_password(password))
        self.assertTrue(owner.must_change_password)


class OwnerAuthorizationRegressionTests(ApiTestCase):

    def test_required_fields_and_no_database_mutation(self):
        self.authenticate(self.vet_token())

        valid = {
            "full_name": "Synthetic Owner",
            "phone_number": "5551110004",
        }

        before = User.objects.count()

        for field in ("full_name", "phone_number"):
            for blank in (False, True):
                with self.subTest(field=field, blank=blank):
                    payload = valid.copy()

                    if blank:
                        payload[field] = ""
                    else:
                        payload.pop(field)

                    response = self.client.post(
                        "/api/v1/pet-owners",
                        payload,
                        format="json",
                    )

                    self.assertEqual(response.status_code, 422)
                    self.assertEqual(User.objects.count(), before)

    def test_unauthorized_creation_has_no_side_effects(self):
        created = self.create_owner_as_vet()
        token = self.activate_owner(created)

        payload = {
            "full_name": "Unauthorized Owner",
            "phone_number": "5551110005",
        }

        before = User.objects.count()

        self.authenticate(token)

        response = self.client.post(
            "/api/v1/pet-owners",
            payload,
            format="json",
        )

        self.assertEqual(response.status_code, 403)
        self.assertEqual(User.objects.count(), before)

        self.client.credentials()

        response = self.client.post(
            "/api/v1/pet-owners",
            payload,
            format="json",
        )

        self.assertEqual(response.status_code, 401)
        self.assertEqual(User.objects.count(), before)

    def test_owner_cannot_access_foreign_contact_details(self):
        first = self.create_owner_as_vet(
            full_name="Synthetic Owner A",
        )
        second = self.create_owner_as_vet(
            full_name="Synthetic Owner B",
            phone_number="5551110006",
        )

        token = self.activate_owner(second)
        self.authenticate(token)

        owner_id = first.data["owner"]["id"]

        response = self.client.get(
            f"/api/v1/pet-owners/{owner_id}"
        )

        self.assertIn(response.status_code, (403, 404))
        self.assertNotIn("phone_number", response.data)
        self.assertNotIn("full_name", response.data)

    def test_invalid_password_change_preserves_pending_state(self):
        created = self.create_owner_as_vet()

        owner_id = created.data["owner"]["id"]
        temporary = created.data["temporary_password"]

        token = self.login(
            owner_id=owner_id,
            password=temporary,
        ).data["access_token"]

        response = self.change_password(
            token,
            current_password=temporary,
            new_password=self.NEW_PASSWORD,
            new_password_confirmation="Mismatch",
        )

        self.assertEqual(response.status_code, 422)

        owner = User.objects.get(owner_id=owner_id)

        self.assertTrue(owner.must_change_password)
        self.assertTrue(owner.check_password(temporary))

        self.authenticate(token)

        response = self.client.get("/api/v1/pets")

        self.assertEqual(response.status_code, 403)
        self.assertEqual(
            response.data["code"],
            "PASSWORD_CHANGE_REQUIRED",
        )

    def test_changed_password_is_securely_stored(self):
        created = self.create_owner_as_vet()
        owner_id = created.data["owner"]["id"]
        temporary = created.data["temporary_password"]

        self.activate_owner(created)

        owner = User.objects.get(owner_id=owner_id)

        self.assertFalse(owner.must_change_password)
        self.assertNotEqual(owner.password, self.NEW_PASSWORD)
        self.assertTrue(owner.check_password(self.NEW_PASSWORD))
        self.assertFalse(owner.check_password(temporary))
