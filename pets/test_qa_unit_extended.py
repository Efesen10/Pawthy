from datetime import timedelta
from types import SimpleNamespace

from django.test import SimpleTestCase
from django.utils import timezone

from accounts.models import User
from pets.catalogues import CLINIC_TZ, LIFE_STAGES, SYMPTOM_GROUPS
from pets.permissions import PetAccessPermission
from pets.serializers import (
    PetSerializer,
    VetPetUpdateSerializer,
    ObservationItemSerializer,
    ObservationSerializer,
    MedicalRecordInputSerializer,
)


class PetValidationExtendedUnitTests(SimpleTestCase):

    def setUp(self):
        self.today = timezone.localdate(timezone=CLINIC_TZ)
        self.data = {
            "name": "Synthetic Pet",
            "species_code": "CAT",
            "sex": "FEMALE",
            "life_stage": next(iter(LIFE_STAGES["CAT"])),
            "date_of_birth": str(self.today - timedelta(days=365)),
            "birth_date_accuracy": "ESTIMATED",
            "microchip_status": "NO",
        }

    def test_invalid_life_stage(self):
        self.data["life_stage"] = "INVALID"
        serializer = PetSerializer(data=self.data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("life_stage", serializer.errors)

    def test_other_species_requires_name(self):
        self.data["species_code"] = "OTHER"
        self.data["life_stage"] = next(iter(LIFE_STAGES["OTHER"]))
        serializer = PetSerializer(data=self.data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("other_species_name", serializer.errors)

    def test_other_species_with_name_is_valid(self):
        self.data["species_code"] = "OTHER"
        self.data["life_stage"] = next(iter(LIFE_STAGES["OTHER"]))
        self.data["other_species_name"] = "Rabbit"
        serializer = PetSerializer(data=self.data)
        self.assertTrue(serializer.is_valid(), serializer.errors)

    def test_microchip_number_requires_yes_status(self):
        self.data["microchip_number"] = "123456789012345"
        serializer = PetSerializer(data=self.data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("microchip_number", serializer.errors)

    def test_read_only_owner_identity_is_rejected(self):
        self.data["owner_id"] = "OWNER-999"
        serializer = PetSerializer(data=self.data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("owner_id", serializer.errors)

    def test_estimated_age_calculation(self):
        pet = SimpleNamespace(
            date_of_birth=self.today.replace(day=1)
        )
        self.assertEqual(
            PetSerializer().get_estimated_age_months(pet), 0
        )

    def test_future_birth_date_age_is_not_negative(self):
        pet = SimpleNamespace(
            date_of_birth=self.today + timedelta(days=365)
        )
        self.assertEqual(
            PetSerializer().get_estimated_age_months(pet), 0
        )


class PetUpdateExtendedUnitTests(SimpleTestCase):

    def setUp(self):
        self.today = timezone.localdate(timezone=CLINIC_TZ)
        self.pet = SimpleNamespace(
            species_code="CAT",
            life_stage=next(iter(LIFE_STAGES["CAT"])),
            other_species_name="",
            date_of_birth=self.today - timedelta(days=365),
            microchip_status="NO",
            microchip_number="",
        )

    def make_serializer(self, data):
        return VetPetUpdateSerializer(
            instance=self.pet,
            data=data,
            partial=True,
        )

    def test_valid_partial_update(self):
        serializer = self.make_serializer({"name": "Updated Pet"})
        self.assertTrue(serializer.is_valid(), serializer.errors)

    def test_invalid_updated_life_stage(self):
        serializer = self.make_serializer({"life_stage": "INVALID"})
        self.assertFalse(serializer.is_valid())
        self.assertIn("life_stage", serializer.errors)

    def test_valid_life_stage_update(self):
        stage = next(iter(LIFE_STAGES["CAT"]))
        serializer = self.make_serializer({"life_stage": stage})
        self.assertTrue(serializer.is_valid(), serializer.errors)
        self.assertEqual(serializer.validated_data["life_stage"], stage)

    def test_other_species_update_requires_name(self):
        serializer = self.make_serializer({
            "species_code": "OTHER",
            "life_stage": next(iter(LIFE_STAGES["OTHER"])),
        })
        self.assertFalse(serializer.is_valid())
        self.assertIn("other_species_name", serializer.errors)

    def test_other_species_update_with_name(self):
        serializer = self.make_serializer({
            "species_code": "OTHER",
            "life_stage": next(iter(LIFE_STAGES["OTHER"])),
            "other_species_name": "Rabbit",
        })
        self.assertTrue(serializer.is_valid(), serializer.errors)

    def test_future_birth_date_update_is_rejected(self):
        serializer = self.make_serializer({
            "date_of_birth": str(self.today + timedelta(days=1)),
        })
        self.assertFalse(serializer.is_valid())
        self.assertIn("date_of_birth", serializer.errors)

    def test_microchip_yes_requires_number(self):
        serializer = self.make_serializer({
            "microchip_status": "YES",
        })
        self.assertFalse(serializer.is_valid())
        self.assertIn("microchip_number", serializer.errors)

    def test_microchip_yes_with_number(self):
        serializer = self.make_serializer({
            "microchip_status": "YES",
            "microchip_number": "123456789012345",
        })
        self.assertTrue(serializer.is_valid(), serializer.errors)

    def test_microchip_no_rejects_number(self):
        serializer = self.make_serializer({
            "microchip_status": "NO",
            "microchip_number": "123456789012345",
        })
        self.assertFalse(serializer.is_valid())
        self.assertIn("microchip_number", serializer.errors)

    def test_disabling_microchip_clears_number(self):
        self.pet.microchip_status = "YES"
        self.pet.microchip_number = "123456789012345"

        serializer = self.make_serializer({
            "microchip_status": "NO",
        })
        self.assertTrue(serializer.is_valid(), serializer.errors)
        self.assertEqual(
            serializer.validated_data["microchip_number"], ""
        )


class ObservationExtendedUnitTests(SimpleTestCase):

    def test_unknown_symptom_is_rejected(self):
        category = next(iter(SYMPTOM_GROUPS))
        serializer = ObservationItemSerializer(data={
            "category": category,
            "symptom_code": "INVALID_SYMPTOM",
        })
        self.assertFalse(serializer.is_valid())
        self.assertIn("symptom_code", serializer.errors)

    def test_other_symptom_requires_description(self):
        category, code = next(
            (category, code)
            for category, codes in SYMPTOM_GROUPS.items()
            for code in codes
            if code.endswith("_OTHER")
        )
        serializer = ObservationItemSerializer(data={
            "category": category,
            "symptom_code": code,
        })
        self.assertFalse(serializer.is_valid())
        self.assertIn("custom_description", serializer.errors)

    def test_other_symptom_with_description(self):
        category, code = next(
            (category, code)
            for category, codes in SYMPTOM_GROUPS.items()
            for code in codes
            if code.endswith("_OTHER")
        )
        serializer = ObservationItemSerializer(data={
            "category": category,
            "symptom_code": code,
            "custom_description": "Synthetic observation",
        })
        self.assertTrue(serializer.is_valid(), serializer.errors)

    def test_future_observation_is_rejected(self):
        serializer = ObservationSerializer(data={
            "observed_at": (
                timezone.now() + timedelta(days=1)
            ).isoformat(),
            "notes": "Synthetic observation",
        })
        self.assertFalse(serializer.is_valid())
        self.assertIn("observed_at", serializer.errors)

    def test_notes_only_observation(self):
        serializer = ObservationSerializer(data={
            "notes": "Synthetic observation",
        })
        self.assertTrue(serializer.is_valid(), serializer.errors)

    def test_normal_only_observation(self):
        serializer = ObservationSerializer(data={
            "normal_no_concerns": True,
        })
        self.assertTrue(serializer.is_valid(), serializer.errors)


class ClinicalValidationExtendedUnitTests(SimpleTestCase):

    def test_future_visit_date_is_rejected(self):
        tomorrow = (
            timezone.localdate(timezone=CLINIC_TZ)
            + timedelta(days=1)
        )
        serializer = MedicalRecordInputSerializer(data={
            "visit_date": str(tomorrow),
            "visit_type": "ROUTINE_CHECKUP",
        })
        self.assertFalse(serializer.is_valid())
        self.assertIn("visit_date", serializer.errors)


class PetPermissionExtendedUnitTests(SimpleTestCase):

    def check_permission(self, role, method, view):
        request = SimpleNamespace(
            user=SimpleNamespace(role=role),
            method=method,
        )
        return PetAccessPermission().has_permission(request, view)

    def test_owner_can_read(self):
        self.assertTrue(self.check_permission(
            User.Role.OWNER, "GET", SimpleNamespace()
        ))

    def test_vet_can_read(self):
        self.assertTrue(self.check_permission(
            User.Role.VET, "GET", SimpleNamespace()
        ))

    def test_unknown_role_cannot_read(self):
        self.assertFalse(self.check_permission(
            "unknown", "GET", SimpleNamespace()
        ))

    def test_vet_can_write_when_authorized(self):
        view = SimpleNamespace(write_roles=(User.Role.VET,))
        self.assertTrue(self.check_permission(
            User.Role.VET, "POST", view
        ))

    def test_owner_cannot_write_vet_only_resource(self):
        view = SimpleNamespace(write_roles=(User.Role.VET,))
        self.assertFalse(self.check_permission(
            User.Role.OWNER, "POST", view
        ))

    def test_write_denied_by_default(self):
        self.assertFalse(self.check_permission(
            User.Role.VET, "POST", SimpleNamespace()
        ))

    def test_owner_can_write_owner_only_resource(self):
        view = SimpleNamespace(write_roles=(User.Role.OWNER,))
        self.assertTrue(self.check_permission(
            User.Role.OWNER, "POST", view
        ))

    def test_vet_cannot_write_owner_only_resource(self):
        view = SimpleNamespace(write_roles=(User.Role.OWNER,))
        self.assertFalse(self.check_permission(
            User.Role.VET, "POST", view
        ))