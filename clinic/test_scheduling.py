from datetime import datetime, timedelta

from rest_framework.test import APITestCase

from accounts.test_helpers import ApiHelpers
from pets.catalogues import CLINIC_TZ


class SchedulingTests(ApiHelpers, APITestCase):
    def setUp(self):
        self.setup_clinic()
        self.start = datetime.combine(self.today + timedelta(days=1), datetime.min.time(), CLINIC_TZ).replace(hour=10)
        self.end = self.start + timedelta(minutes=30)
        self.schedule = {"timezone": "Europe/Istanbul", "periods": [
            {"day_of_week": self.start.isoweekday(), "start_time": "09:00", "end_time": "17:00"}
        ]}
        self.assertEqual(self.call("put", "/veterinarian/schedule", self.vet_token, self.schedule).status_code, 200)

    def appointment(self, **extra):
        return {"owner_id": self.owner.owner_id, "starts_at": self.start.isoformat(),
                "ends_at": self.end.isoformat(), "pets": [{"pet_id": str(self.pet.pk), "visit_type": "VACCINATION"}],
                "notes": "private note", **extra}

    def create(self, **extra):
        return self.call("post", "/appointments", self.vet_token, self.appointment(**extra))

    def calendar(self):
        return self.call("get", "/availability/calendar", None, {
            "from": self.start.isoformat(), "to": self.end.isoformat(), "view": "day"})

    def test_create_conflict_cancel_and_rebook(self):
        first = self.create()
        self.assertEqual(first.status_code, 201, first.data)
        self.assertEqual(self.create().status_code, 409)
        self.assertEqual(self.calendar().data["intervals"][0]["status"], "BUSY")
        path = "/appointments/" + first.data["id"]
        self.assertEqual(self.call("patch", path, self.vet_token, {"status": "CANCELLED"}).status_code, 200)
        self.assertEqual(self.calendar().data["intervals"][0]["status"], "AVAILABLE")
        self.assertEqual(self.create().status_code, 201)
        self.assertEqual(self.call("patch", path, self.vet_token, {"status": "CONFIRMED"}).status_code, 409)

    def test_owner_privacy_and_no_booking(self):
        first = self.create()
        self.assertEqual(first.status_code, 201)
        path = "/appointments/" + first.data["id"]
        token = self.owner_token(self.owner, self.owner_temp)
        other = self.owner_token(self.other_owner, self.other_temp)
        own = self.call("get", path, token)
        self.assertEqual(own.status_code, 200)
        self.assertNotIn("notes", own.data)
        self.assertNotIn("owner_name", own.data)
        self.assertEqual(self.call("get", path, other).status_code, 404)
        self.assertEqual(self.call("get", "/appointments", other).data["items"], [])
        self.assertEqual(self.call("post", "/appointments", token, self.appointment()).status_code, 403)
        self.assertEqual(self.call("patch", path, token, {"status": "CANCELLED"}).status_code, 403)
        self.assertEqual(self.call("get", "/appointments").status_code, 401)
        self.assertEqual(set(self.calendar().data["intervals"][0]), {"starts_at", "ends_at", "status"})

    def test_invalid_dates_pets_and_weekly_periods(self):
        self.assertEqual(self.create(ends_at=(self.start + timedelta(minutes=9)).isoformat()).status_code, 422)
        self.assertEqual(self.create(starts_at="2026-12-14T10:00:00").status_code, 422)
        self.assertEqual(self.create(pets=[{"pet_id": str(self.pet.pk)}, {"pet_id": str(self.pet.pk)}]).status_code, 422)
        other = self.make_pet(self.other_owner, "Other pet")
        self.assertEqual(self.create(pets=[{"pet_id": str(other.pk)}]).status_code, 404)
        self.assertEqual(self.create(pets=[{"pet_id": str(self.pet.pk), "visit_type": "OTHER"}]).status_code, 422)
        bad = dict(self.schedule, periods=self.schedule["periods"] * 2)
        self.assertEqual(self.call("put", "/veterinarian/schedule", self.vet_token, bad).status_code, 422)

    def test_block_override_and_permissions(self):
        data = {"starts_at": self.start.isoformat(), "ends_at": self.end.isoformat(), "status": "BUSY", "note": "private"}
        block = self.call("post", "/availability/blocks", self.vet_token, data)
        self.assertEqual(block.status_code, 201, block.data)
        self.assertEqual(self.call("post", "/availability/blocks", self.vet_token, data).status_code, 409)
        self.assertEqual(self.create().status_code, 409)
        self.assertNotIn("private", str(self.calendar().data))
        token = self.owner_token(self.owner, self.owner_temp)
        self.assertEqual(self.call("get", "/veterinarian/calendar", token).status_code, 403)
        self.assertEqual(self.call("get", "/availability/blocks", token).status_code, 403)
        path = "/availability/blocks/" + block.data["id"]
        self.assertEqual(self.call("patch", path, self.vet_token, {"status": "AVAILABLE"}).status_code, 200)
        self.assertEqual(self.create().status_code, 201)
        self.assertEqual(self.call("delete", path, self.vet_token).status_code, 204)
        self.assertEqual(self.calendar().data["intervals"][0]["status"], "BUSY")

    def test_legacy_busy_and_vet_calendar(self):
        legacy = self.call("post", "/busy-times", self.vet_token, {
            "starts_at": self.start.isoformat(), "ends_at": self.end.isoformat(), "reason": "private"})
        self.assertEqual(legacy.status_code, 201)
        self.assertEqual(self.create().status_code, 409)
        self.assertEqual(self.call("delete", "/busy-times/" + legacy.data["id"], self.vet_token).status_code, 204)
        self.assertEqual(self.create().status_code, 201)
        data = self.call("get", "/veterinarian/calendar", self.vet_token,
                         {"view": "day", "date": self.start.date().isoformat()})
        self.assertEqual(data.status_code, 200)
        self.assertEqual(data.data["events"][0]["kind"], "APPOINTMENT")
        self.assertEqual(data.data["events"][0]["appointment"]["notes"], "private note")

    def test_reschedule_and_adjacent_intervals(self):
        first = self.create()
        self.assertEqual(first.status_code, 201)
        second = self.create(starts_at=self.end.isoformat(), ends_at=(self.end + timedelta(minutes=30)).isoformat())
        self.assertEqual(second.status_code, 201)
        path = "/appointments/" + first.data["id"]
        self.assertEqual(self.call("patch", path, self.vet_token, {
            "ends_at": (self.end + timedelta(minutes=1)).isoformat()}).status_code, 409)
        self.assertEqual(self.call("get", "/appointments", self.vet_token, {"limit": 1}).status_code, 200)


    def test_optional_visit_category_and_pagination(self):
        first = self.create(pets=[{"pet_id": str(self.pet.pk)}])
        self.assertEqual(first.status_code, 201)
        self.assertNotIn("visit_type", first.data["pets"][0])
        second = self.create(starts_at=self.end.isoformat(), ends_at=(self.end + timedelta(minutes=30)).isoformat())
        self.assertEqual(second.status_code, 201)
        page = self.call("get", "/appointments", self.vet_token, {"limit": 1})
        self.assertEqual(page.data["items"][0]["id"], first.data["id"])
        self.assertTrue(page.data["next_cursor"])
        next_page = self.call("get", "/appointments", self.vet_token, {"limit": 1, "cursor": page.data["next_cursor"]})
        self.assertEqual(next_page.data["items"][0]["id"], second.data["id"])
        self.assertIsNone(next_page.data["next_cursor"])
