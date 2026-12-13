import uuid
from datetime import timedelta

from rest_framework.test import APITestCase

from accounts.test_helpers import ApiHelpers

from .models import Vaccination


class VaccinationBase(ApiHelpers, APITestCase):
    def setUp(self):
        self.setup_clinic()

    def make(self, pet=None, **kwargs):
        values = {
            "pet": pet or self.pet,
            "veterinarian": self.vet,
            "vaccine_name": "Rabies vaccine",
            "administration_date": self.today,
        }
        values.update(kwargs)
        return Vaccination.objects.create(**values)

    def reminder(self, days, pet=None, **kwargs):
        return self.make(
            pet=pet,
            reminder_due_date=self.today + timedelta(days=days),
            reminder_state="ACTIVE",
            **kwargs,
        )


class VaccinationTests(VaccinationBase):
    def body(self, **overrides):
        data = {
            "vaccine_name": "Rabies vaccine",
            "administration_date": self.today.isoformat(),
        }
        data.update(overrides)
        return data

    def create(self, payload=None, token=None, pet=None):
        pet = pet or self.pet
        return self.call(
            "post",
            f"/pets/{pet.id}/vaccinations",
            token or self.vet_token,
            self.body() if payload is None else payload,
        )

    def patch(self, vaccination, payload, token=None, pet=None):
        pet = pet or self.pet
        return self.call(
            "patch",
            f"/pets/{pet.id}/vaccinations/{vaccination.id}",
            token or self.vet_token,
            payload,
        )

    def reminders(self, **params):
        response = self.call("get", "/vaccination-reminders", self.vet_token, params or None)
        self.assertEqual(response.status_code, 200)
        return response.data["items"]

    def test_vet_records_vaccination_with_reminder(self):
        due = (self.today + timedelta(days=365)).isoformat()
        response = self.create(self.body(next_due_date=due, additional_notes="Left shoulder"))
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["pet_id"], str(self.pet.id))
        self.assertEqual(response.data["next_due_date"], due)
        self.assertEqual(response.data["additional_notes"], "Left shoulder")
        self.assertNotIn("previous_vaccination_id", response.data)
        vaccination = Vaccination.objects.get(pk=response.data["id"])
        self.assertEqual(vaccination.veterinarian, self.vet)
        self.assertEqual(vaccination.reminder_state, "ACTIVE")

    def test_vaccination_without_due_date_has_no_reminder(self):
        response = self.create()
        self.assertEqual(response.status_code, 201)
        self.assertIsNone(response.data["next_due_date"])
        self.assertEqual(self.reminders(), [])

    def test_required_fields_and_validation(self):
        missing = self.create({"additional_notes": "x"})
        self.assert_problem(missing, 422, "VALIDATION_ERROR")
        self.assertTrue({"vaccine_name", "administration_date"} <= self.error_fields(missing))
        future = (self.today + timedelta(days=1)).isoformat()
        response = self.create(self.body(administration_date=future))
        self.assertIn("administration_date", self.error_fields(response))
        before = (self.today - timedelta(days=1)).isoformat()
        response = self.create(self.body(next_due_date=before))
        self.assertIn("next_due_date", self.error_fields(response))
        for extra in ({"pet_id": str(uuid.uuid4())}, {"id": str(uuid.uuid4())}, {"veterinarian_id": "1"}):
            self.assert_problem(self.create(self.body(**extra)), 422, "VALIDATION_ERROR")
        self.assertEqual(Vaccination.objects.count(), 0)

    def test_owner_cannot_record(self):
        token = self.owner_token(self.owner, self.owner_temp)
        self.assert_problem(self.create(token=token), 403, "FORBIDDEN")
        self.assertEqual(Vaccination.objects.count(), 0)

    def test_owner_reads_own_history_other_owner_gets_404(self):
        self.make()
        url = f"/pets/{self.pet.id}/vaccinations"
        own = self.call("get", url, self.owner_token(self.owner, self.owner_temp))
        self.assertEqual(own.status_code, 200)
        self.assertEqual(len(own.data["items"]), 1)
        other = self.call("get", url, self.owner_token(self.other_owner, self.other_temp))
        self.assert_problem(other, 404, "NOT_FOUND")

    def test_history_is_newest_first_and_paginated(self):
        for days in (10, 5, 1):
            self.make(administration_date=self.today - timedelta(days=days))
        url = f"/pets/{self.pet.id}/vaccinations"
        first = self.call("get", url, self.vet_token, {"limit": 2})
        self.assertEqual(
            [i["administration_date"] for i in first.data["items"]],
            [(self.today - timedelta(days=1)).isoformat(), (self.today - timedelta(days=5)).isoformat()],
        )
        second = self.call("get", url, self.vet_token, {"limit": 2, "cursor": first.data["next_cursor"]})
        self.assertEqual(
            [i["administration_date"] for i in second.data["items"]],
            [(self.today - timedelta(days=10)).isoformat()],
        )
        self.assertIsNone(second.data["next_cursor"])

    def test_linked_previous_vaccination_completes_old_reminder(self):
        previous = self.reminder(3)
        response = self.create(self.body(previous_vaccination_id=str(previous.id)))
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["previous_vaccination_id"], str(previous.id))
        previous.refresh_from_db()
        self.assertEqual(previous.reminder_state, "COMPLETED")
        self.assertEqual(self.reminders(), [])
        completed = self.reminders(status="COMPLETED")
        self.assertEqual([i["id"] for i in completed], [str(previous.id)])
        self.assertEqual(completed[0]["status"], "COMPLETED")

    def test_previous_vaccination_of_another_pet_rejected(self):
        other_pet = self.make_pet(self.other_owner, "Rex")
        other = self.reminder(3, pet=other_pet)
        response = self.create(self.body(previous_vaccination_id=str(other.id)))
        self.assert_problem(response, 422, "VALIDATION_ERROR")
        self.assertIn("PREVIOUS_VACCINATION_INVALID", self.error_codes(response))
        other.refresh_from_db()
        self.assertEqual(other.reminder_state, "ACTIVE")
        self.assertEqual(Vaccination.objects.filter(pet=self.pet).count(), 0)
        for bad in (str(uuid.uuid4()), "nope"):
            response = self.create(self.body(previous_vaccination_id=bad))
            self.assertIn("previous_vaccination_id", self.error_fields(response))

    def test_patch_updates_fields_and_clears_reminder(self):
        due = self.today + timedelta(days=30)
        vaccination = self.reminder(30)
        response = self.patch(vaccination, {"additional_notes": "Booster"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["additional_notes"], "Booster")
        self.assertEqual(response.data["next_due_date"], due.isoformat())
        cleared = self.patch(vaccination, {"next_due_date": None})
        self.assertEqual(cleared.status_code, 200)
        self.assertIsNone(cleared.data["next_due_date"])
        vaccination.refresh_from_db()
        self.assertEqual(vaccination.reminder_state, "DISCONTINUED")
        discontinued = self.reminders(status="DISCONTINUED")
        self.assertEqual([i["id"] for i in discontinued], [str(vaccination.id)])
        history = self.call("get", f"/pets/{self.pet.id}/vaccinations", self.vet_token)
        self.assertEqual(len(history.data["items"]), 1)

    def test_patch_sets_due_date_again(self):
        vaccination = self.reminder(30)
        self.patch(vaccination, {"next_due_date": None})
        new_due = (self.today + timedelta(days=60)).isoformat()
        response = self.patch(vaccination, {"next_due_date": new_due})
        self.assertEqual(response.data["next_due_date"], new_due)
        vaccination.refresh_from_db()
        self.assertEqual(vaccination.reminder_state, "ACTIVE")
        before = (self.today - timedelta(days=1)).isoformat()
        bad = self.patch(vaccination, {"next_due_date": before})
        self.assertIn("next_due_date", self.error_fields(bad))

    def test_patch_of_another_pets_vaccination_is_404(self):
        other_pet = self.make_pet(self.owner, "Milo")
        vaccination = self.make()
        response = self.patch(vaccination, {"additional_notes": "x"}, pet=other_pet)
        self.assert_problem(response, 404, "NOT_FOUND")

    def test_owner_cannot_patch(self):
        vaccination = self.make()
        token = self.owner_token(self.owner, self.owner_temp)
        response = self.patch(vaccination, {"additional_notes": "x"}, token=token)
        self.assert_problem(response, 403, "FORBIDDEN")


class ReminderTests(VaccinationBase):
    def fetch(self, token=None, **params):
        return self.call("get", "/vaccination-reminders", token or self.vet_token, params or None)

    def test_default_list_statuses_and_window(self):
        for days in (-3, 0, 5, 30):
            self.reminder(days)
        response = self.fetch()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            sorted(i["status"] for i in response.data["items"]),
            ["DUE_TODAY", "OVERDUE", "UPCOMING"],
        )
        for item in response.data["items"]:
            self.assertEqual(
                set(item),
                {"id", "pet_id", "pet_name", "owner_id", "vaccine_name", "due_date", "status"},
            )
            self.assertEqual(item["pet_name"], "Luna")
            self.assertEqual(item["owner_id"], self.owner.owner_id)

    def test_status_filter_includes_hidden_upcoming(self):
        for days in (-3, 0, 5, 30):
            self.reminder(days)
        self.assertEqual(len(self.fetch(status="UPCOMING").data["items"]), 2)
        self.assertEqual(len(self.fetch(status="OVERDUE").data["items"]), 1)
        self.assertEqual(len(self.fetch(status="DUE_TODAY").data["items"]), 1)

    def test_owner_sees_only_own_pets(self):
        other_pet = self.make_pet(self.other_owner, "Rex")
        self.reminder(1)
        self.reminder(1, pet=other_pet)
        token = self.owner_token(self.owner, self.owner_temp)
        own = self.fetch(token)
        self.assertEqual([i["pet_name"] for i in own.data["items"]], ["Luna"])
        self.assertEqual(len(self.fetch().data["items"]), 2)

    def test_deceased_pet_reminders_are_discontinued(self):
        self.reminder(2)
        self.pet.clinical_status = "DECEASED"
        self.pet.save()
        self.assertEqual(self.fetch().data["items"], [])
        self.assertEqual(self.fetch(status="UPCOMING").data["items"], [])
        discontinued = self.fetch(status="DISCONTINUED").data["items"]
        self.assertEqual(len(discontinued), 1)
        self.assertEqual(discontinued[0]["status"], "DISCONTINUED")

    def test_pet_filter_and_bad_inputs(self):
        milo = self.make_pet(self.owner, "Milo")
        self.reminder(1)
        self.reminder(1, pet=milo)
        luna_only = self.fetch(pet_id=str(self.pet.id))
        self.assertEqual([i["pet_name"] for i in luna_only.data["items"]], ["Luna"])
        self.assert_problem(self.fetch(pet_id="not-a-uuid"), 400, "BAD_REQUEST")
        self.assert_problem(self.fetch(status="BOGUS"), 400, "BAD_REQUEST")

    def test_pagination(self):
        for days in (1, 2, 3):
            self.reminder(days)
        first = self.fetch(limit=2)
        self.assertEqual(len(first.data["items"]), 2)
        self.assertIsNotNone(first.data["next_cursor"])
        second = self.fetch(limit=2, cursor=first.data["next_cursor"])
        self.assertEqual(len(second.data["items"]), 1)
        self.assertIsNone(second.data["next_cursor"])

    def test_requires_authentication(self):
        response = self.call("get", "/vaccination-reminders")
        self.assert_problem(response, 401, "UNAUTHORIZED")


class VaccineCatalogueTests(ApiHelpers, APITestCase):
    def setUp(self):
        self.setup_clinic()

    def test_catalogue_roles_and_manual_species(self):
        self.assertEqual(self.call("get", "/species/CAT/vaccines").status_code, 401)
        cat = self.call("get", "/species/CAT/vaccines", self.vet_token)
        self.assertEqual(cat.status_code, 200)
        self.assertEqual(cat.data, [{"name": "Rabies vaccine", "species_code": "CAT"}])
        token = self.owner_token(self.owner, self.owner_temp)
        self.assertEqual(self.call("get", "/species/OTHER/vaccines", token).data, [])
        self.assertEqual(self.call("get", "/species/UNKNOWN/vaccines", token).status_code, 404)
