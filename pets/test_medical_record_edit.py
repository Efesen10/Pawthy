import uuid
from datetime import timedelta

from django.utils import timezone
from rest_framework.test import APITestCase

from accounts.test_helpers import ApiHelpers

from .models import MedicalRecord


class MedicalRecordEditTests(ApiHelpers, APITestCase):
    def setUp(self):
        self.setup_clinic()
        self.record = MedicalRecord.objects.create(
            pet=self.pet,
            veterinarian=self.vet,
            visit_date=self.today,
            visit_type="ILLNESS",
            diagnosis="Gastritis",
        )

    def patch(self, payload, token=None, pet=None, record=None):
        pet = pet or self.pet
        record = record or self.record.id
        return self.call(
            "patch",
            f"/pets/{pet.id}/medical-records/{record}",
            token or self.vet_token,
            payload,
        )

    def test_updates_only_provided_fields(self):
        response = self.patch({"diagnosis": "Resolved", "treatment": "Rest"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["diagnosis"], "Resolved")
        self.assertEqual(response.data["treatment"], "Rest")
        self.assertEqual(response.data["visit_type"], "ILLNESS")
        self.record.refresh_from_db()
        self.assertEqual(self.record.diagnosis, "Resolved")
        self.assertEqual(self.record.visit_date, self.today)

    def test_changes_visit_type_and_date(self):
        response = self.patch({"visit_type": "FOLLOW_UP", "visit_date": "2025-05-01"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["visit_type"], "FOLLOW_UP")
        self.assertEqual(response.data["visit_date"], "2025-05-01")

    def test_empty_patch_changes_nothing(self):
        response = self.patch({})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["diagnosis"], "Gastritis")

    def test_invalid_values_rejected(self):
        tomorrow = (self.today + timedelta(days=1)).isoformat()
        bad_payloads = (
            {"visit_type": "CHECKUP"},
            {"visit_type": None},
            {"visit_date": tomorrow},
            {"visit_date": None},
            {"pet_id": str(uuid.uuid4())},
            {"deleted_at": "2026-01-01T00:00:00Z"},
        )
        for payload in bad_payloads:
            self.assert_problem(self.patch(payload), 422, "VALIDATION_ERROR")
        self.record.refresh_from_db()
        self.assertEqual(self.record.visit_type, "ILLNESS")
        self.assertEqual(self.record.visit_date, self.today)

    def test_owner_cannot_edit(self):
        token = self.owner_token(self.owner, self.owner_temp)
        response = self.patch({"diagnosis": "Changed"}, token=token)
        self.assert_problem(response, 403, "FORBIDDEN")
        self.record.refresh_from_db()
        self.assertEqual(self.record.diagnosis, "Gastritis")

    def test_anonymous_cannot_edit(self):
        response = self.call(
            "patch",
            f"/pets/{self.pet.id}/medical-records/{self.record.id}",
            None,
            {"diagnosis": "Changed"},
        )
        self.assert_problem(response, 401, "UNAUTHORIZED")

    def test_record_of_another_pet_returns_404(self):
        other_pet = self.make_pet(self.owner, "Milo")
        response = self.patch({"diagnosis": "Changed"}, pet=other_pet)
        self.assert_problem(response, 404, "NOT_FOUND")
        self.record.refresh_from_db()
        self.assertEqual(self.record.diagnosis, "Gastritis")

    def test_deleted_record_returns_404(self):
        MedicalRecord.objects.filter(pk=self.record.pk).update(deleted_at=timezone.now())
        response = self.patch({"diagnosis": "Changed"})
        self.assert_problem(response, 404, "NOT_FOUND")

    def test_unknown_record_returns_404(self):
        for record_id in (uuid.uuid4(), "not-a-uuid"):
            response = self.patch({"diagnosis": "Changed"}, record=record_id)
            self.assert_problem(response, 404, "NOT_FOUND")

    def test_owner_sees_edit_in_history(self):
        self.patch({"diagnosis": "Resolved"})
        token = self.owner_token(self.owner, self.owner_temp)
        response = self.call("get", f"/pets/{self.pet.id}/medical-records", token)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["items"][0]["diagnosis"], "Resolved")
