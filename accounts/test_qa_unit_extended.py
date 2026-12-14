from types import SimpleNamespace
from unittest.mock import Mock, patch

from django.core.exceptions import ValidationError
from django.test import SimpleTestCase

from accounts.serializers import (
    LoginSerializer,
    ChangePasswordSerializer,
    OwnerAccountSerializer,
    owner_to_dict,
    provisioned_to_dict,
)
from accounts.permissions import IsVet, PasswordChangeNotRequired


class LoginValidationUnitTests(SimpleTestCase):

    def test_owner_login_is_valid(self):
        serializer = LoginSerializer(data={
            "owner_id": "OWNER-001",
            "password": "ExamplePassword123!",
        })
        self.assertTrue(serializer.is_valid(), serializer.errors)

    def test_vet_login_is_valid(self):
        serializer = LoginSerializer(data={
            "email": "vet@example.com",
            "password": "ExamplePassword123!",
        })
        self.assertTrue(serializer.is_valid(), serializer.errors)

    def test_missing_login_identity_is_rejected(self):
        serializer = LoginSerializer(data={
            "password": "ExamplePassword123!",
        })
        self.assertFalse(serializer.is_valid())

    def test_multiple_login_identities_are_rejected(self):
        serializer = LoginSerializer(data={
            "owner_id": "OWNER-001",
            "email": "vet@example.com",
            "password": "ExamplePassword123!",
        })
        self.assertFalse(serializer.is_valid())

    def test_unknown_field_is_rejected(self):
        serializer = LoginSerializer(data={
            "owner_id": "OWNER-001",
            "password": "ExamplePassword123!",
            "role": "vet",
        })
        self.assertFalse(serializer.is_valid())
        self.assertIn("role", serializer.errors)


class OwnerValidationUnitTests(SimpleTestCase):

    def test_phone_number_normalization(self):
        serializer = OwnerAccountSerializer(data={
            "full_name": "Synthetic Owner",
            "phone_number": "+90 (555) 123-4567",
        })
        self.assertTrue(serializer.is_valid(), serializer.errors)
        self.assertEqual(
            serializer.validated_data["phone_number"],
            "+905551234567",
        )

    def test_invalid_phone_numbers(self):
        for phone in ("123", "abcdefg", "1234567890123456"):
            with self.subTest(phone=phone):
                serializer = OwnerAccountSerializer(data={
                    "full_name": "Synthetic Owner",
                    "phone_number": phone,
                })
                self.assertFalse(serializer.is_valid())
                self.assertIn("phone_number", serializer.errors)

    def test_owner_representation_with_email(self):
        user = Mock()
        user.owner_id = "OWNER-001"
        user.get_full_name.return_value = "Synthetic Owner"
        user.phone = "+905551234567"
        user.email = "owner@example.com"

        result = owner_to_dict(user)

        self.assertEqual(result["id"], "OWNER-001")
        self.assertEqual(result["full_name"], "Synthetic Owner")
        self.assertEqual(result["phone_number"], user.phone)
        self.assertEqual(result["email"], user.email)

    def test_owner_representation_without_email(self):
        user = Mock()
        user.owner_id = "OWNER-001"
        user.get_full_name.return_value = "Synthetic Owner"
        user.phone = "+905551234567"
        user.email = ""

        result = owner_to_dict(user)

        self.assertNotIn("email", result)

    def test_provisioned_owner_representation(self):
        user = Mock()
        user.owner_id = "OWNER-001"
        user.get_full_name.return_value = "Synthetic Owner"
        user.phone = "+905551234567"
        user.email = ""

        result = provisioned_to_dict(user, "Temporary123!")

        self.assertEqual(result["owner"]["id"], "OWNER-001")
        self.assertEqual(
            result["temporary_password"], "Temporary123!"
        )
        self.assertIs(result["shown_once"], True)


class PasswordValidationUnitTests(SimpleTestCase):

    def setUp(self):
        self.user = Mock()
        self.user.check_password.return_value = True
        self.request = SimpleNamespace(user=self.user)
        self.data = {
            "current_password": "OldPassword123!",
            "new_password": "NewPassword456!",
            "new_password_confirmation": "NewPassword456!",
        }

    def make_serializer(self):
        return ChangePasswordSerializer(
            data=self.data,
            context={"request": self.request},
        )

    def test_incorrect_current_password(self):
        self.user.check_password.return_value = False
        serializer = self.make_serializer()

        self.assertFalse(serializer.is_valid())
        self.assertIn("current_password", serializer.errors)

    def test_password_confirmation_mismatch(self):
        self.data["new_password_confirmation"] = "Different123!"
        serializer = self.make_serializer()

        self.assertFalse(serializer.is_valid())
        self.assertIn(
            "new_password_confirmation", serializer.errors
        )

    def test_reusing_current_password_is_rejected(self):
        self.data["new_password"] = self.data["current_password"]
        self.data["new_password_confirmation"] = (
            self.data["current_password"]
        )
        serializer = self.make_serializer()

        self.assertFalse(serializer.is_valid())
        self.assertIn("new_password", serializer.errors)

    @patch("accounts.serializers.validate_password")
    def test_weak_password_is_rejected(self, validator):
        validator.side_effect = ValidationError("Weak password.")
        serializer = self.make_serializer()

        self.assertFalse(serializer.is_valid())
        self.assertIn("new_password", serializer.errors)

    @patch("accounts.serializers.validate_password")
    def test_valid_password_change(self, validator):
        serializer = self.make_serializer()

        self.assertTrue(serializer.is_valid(), serializer.errors)
        validator.assert_called_once_with(
            self.data["new_password"], self.user
        )


class AccountPermissionUnitTests(SimpleTestCase):

    def test_authenticated_vet_is_allowed(self):
        request = SimpleNamespace(user=SimpleNamespace(
            is_authenticated=True,
            role="vet",
        ))
        self.assertTrue(IsVet().has_permission(request, None))

    def test_owner_is_denied_vet_permission(self):
        request = SimpleNamespace(user=SimpleNamespace(
            is_authenticated=True,
            role="owner",
        ))
        self.assertFalse(IsVet().has_permission(request, None))

    def test_unknown_role_is_denied(self):
        request = SimpleNamespace(user=SimpleNamespace(
            is_authenticated=True,
            role="unknown",
        ))
        self.assertFalse(IsVet().has_permission(request, None))

    def test_unauthenticated_user_is_denied(self):
        request = SimpleNamespace(user=SimpleNamespace(
            is_authenticated=False,
        ))
        self.assertFalse(IsVet().has_permission(request, None))

    def test_pending_password_change_blocks_access(self):
        request = SimpleNamespace(user=SimpleNamespace(
            is_authenticated=True,
            must_change_password=True,
        ))
        self.assertFalse(
            PasswordChangeNotRequired().has_permission(request, None)
        )

    def test_completed_password_change_allows_access(self):
        request = SimpleNamespace(user=SimpleNamespace(
            is_authenticated=True,
            must_change_password=False,
        ))
        self.assertTrue(
            PasswordChangeNotRequired().has_permission(request, None)
        )

    def test_anonymous_password_gate_defers_authentication(self):
        request = SimpleNamespace(user=SimpleNamespace(
            is_authenticated=False,
        ))
        self.assertTrue(
            PasswordChangeNotRequired().has_permission(request, None)
        )