from rest_framework.test import APITestCase

from accounts.models import User
from accounts.test_helpers import ApiHelpers


class ClinicContactTests(ApiHelpers, APITestCase):
    def setUp(self):
        self.setup_clinic()

    def update(self, payload, token="vet"):
        token = self.vet_token if token == "vet" else token
        return self.call("patch", "/clinic/contact", token, payload)

    def test_public_get_defaults_to_empty_phone(self):
        response = self.call("get", "/clinic/contact")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data, {"phone_number": ""})

    def test_public_get_ignores_a_stale_token(self):
        response = self.call("get", "/clinic/contact", "stale-token")
        self.assertEqual(response.status_code, 200)

    def test_vet_updates_contact(self):
        response = self.update(
            {"phone_number": "+90 312 000 00 00", "display_message": "Call us for emergencies."}
        )
        self.assertEqual(response.status_code, 200)
        public = self.call("get", "/clinic/contact")
        self.assertEqual(public.data["phone_number"], "+90 312 000 00 00")
        self.assertEqual(public.data["display_message"], "Call us for emergencies.")

    def test_message_is_optional_and_replaced(self):
        self.update({"phone_number": "+90 312 000 00 00", "display_message": "Hello"})
        self.update({"phone_number": "+90 312 000 00 01"})
        public = self.call("get", "/clinic/contact")
        self.assertEqual(public.data, {"phone_number": "+90 312 000 00 01"})

    def test_validation(self):
        self.assert_problem(self.update({"display_message": "No phone"}), 422, "VALIDATION_ERROR")
        self.assert_problem(self.update({"phone_number": "abc"}), 422, "VALIDATION_ERROR")
        self.assert_problem(
            self.update({"phone_number": "+90 312 000 00 00", "role": "vet"}), 422, "VALIDATION_ERROR"
        )

    def test_owner_and_anonymous_cannot_update(self):
        token = self.owner_token(self.owner, self.owner_temp)
        self.assert_problem(self.update({"phone_number": "+90 312 000 00 00"}, token), 403, "FORBIDDEN")
        self.assert_problem(self.update({"phone_number": "+90 312 000 00 00"}, None), 401, "UNAUTHORIZED")

    def test_vet_with_temporary_password_is_blocked(self):
        User.objects.filter(pk=self.vet.pk).update(must_change_password=True)
        response = self.update({"phone_number": "+90 312 000 00 00"})
        self.assert_problem(response, 403, "PASSWORD_CHANGE_REQUIRED")
