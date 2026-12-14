from datetime import timedelta
from types import SimpleNamespace
from unittest.mock import Mock

from django.test import SimpleTestCase
from django.utils import timezone

from pets.catalogues import CLINIC_TZ
from vaccinations.models import Vaccination
from vaccinations.serializers import VaccinationInputSerializer
from vaccinations.services import reminder_status, _complete_previous


class VaccinationValidationUnitTests(SimpleTestCase):

    def setUp(self):
        self.today = timezone.localdate(timezone=CLINIC_TZ)
        self.data = {
            "vaccine_name": "Synthetic Vaccine",
            "administration_date": str(self.today),
        }

    def test_valid_vaccination(self):
        serializer = VaccinationInputSerializer(data=self.data)
        self.assertTrue(serializer.is_valid(), serializer.errors)

    def test_future_administration_date(self):
        self.data["administration_date"] = str(
            self.today + timedelta(days=1)
        )
        serializer = VaccinationInputSerializer(data=self.data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("administration_date", serializer.errors)

    def test_due_date_before_administration(self):
        self.data["next_due_date"] = str(
            self.today - timedelta(days=1)
        )
        serializer = VaccinationInputSerializer(data=self.data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("next_due_date", serializer.errors)

    def test_valid_future_due_date(self):
        due = self.today + timedelta(days=30)
        self.data["next_due_date"] = str(due)

        serializer = VaccinationInputSerializer(data=self.data)
        self.assertTrue(serializer.is_valid(), serializer.errors)
        self.assertEqual(
            serializer.validated_data["next_due_date"], due
        )

    def test_null_due_date_is_allowed(self):
        self.data["next_due_date"] = None
        serializer = VaccinationInputSerializer(data=self.data)
        self.assertTrue(serializer.is_valid(), serializer.errors)

    def test_invalid_previous_vaccination_id(self):
        self.data["previous_vaccination_id"] = "invalid-uuid"
        serializer = VaccinationInputSerializer(data=self.data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("previous_vaccination_id", serializer.errors)


class VaccinationReminderUnitTests(SimpleTestCase):

    def setUp(self):
        self.today = timezone.localdate(timezone=CLINIC_TZ)

    def make_vaccination(self, state, offset, clinical_status="ACTIVE"):
        return SimpleNamespace(
            reminder_state=state,
            reminder_due_date=self.today + timedelta(days=offset),
            pet=SimpleNamespace(clinical_status=clinical_status),
        )

    def test_upcoming_reminder(self):
        vaccination = self.make_vaccination(Vaccination.ACTIVE, 5)
        self.assertEqual(
            reminder_status(vaccination, self.today), "UPCOMING"
        )

    def test_due_today_reminder(self):
        vaccination = self.make_vaccination(Vaccination.ACTIVE, 0)
        self.assertEqual(
            reminder_status(vaccination, self.today), "DUE_TODAY"
        )

    def test_overdue_reminder(self):
        vaccination = self.make_vaccination(Vaccination.ACTIVE, -5)
        self.assertEqual(
            reminder_status(vaccination, self.today), "OVERDUE"
        )

    def test_completed_reminder(self):
        vaccination = self.make_vaccination(Vaccination.COMPLETED, -5)
        self.assertEqual(
            reminder_status(vaccination, self.today), "COMPLETED"
        )

    def test_discontinued_reminder(self):
        vaccination = self.make_vaccination(
            Vaccination.DISCONTINUED, 5
        )
        self.assertEqual(
            reminder_status(vaccination, self.today), "DISCONTINUED"
        )

    def test_deceased_pet_reminder(self):
        vaccination = self.make_vaccination(
            Vaccination.ACTIVE, 5, "DECEASED"
        )
        self.assertEqual(
            reminder_status(vaccination, self.today), "DISCONTINUED"
        )

    def test_previous_active_reminder_is_completed(self):
        previous = Mock()
        previous.reminder_state = Vaccination.ACTIVE

        _complete_previous(previous)

        self.assertEqual(
            previous.reminder_state, Vaccination.COMPLETED
        )
        previous.save.assert_called_once_with(
            update_fields=["reminder_state"]
        )

    def test_completed_previous_reminder_is_unchanged(self):
        previous = Mock()
        previous.reminder_state = Vaccination.COMPLETED

        _complete_previous(previous)

        self.assertEqual(
            previous.reminder_state, Vaccination.COMPLETED
        )
        previous.save.assert_not_called()