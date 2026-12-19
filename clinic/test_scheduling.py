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

    def test_partial_hour_intervals_match_appointment_and_working_hours(self):
        day = self.start.date()
        self.schedule["periods"][0].update(start_time="09:15", end_time="12:45")
        self.assertEqual(self.call("put", "/veterinarian/schedule", self.vet_token, self.schedule).status_code, 200)
        appointment_start = self.start.replace(hour=11, minute=30)
        appointment_end = appointment_start + timedelta(minutes=30)
        result = self.create(starts_at=appointment_start.isoformat(), ends_at=appointment_end.isoformat())
        self.assertEqual(result.status_code, 201, result.data)
        start = self.start.replace(hour=9, minute=0)
        end = self.start.replace(hour=13, minute=0)
        params = {"view": "day", "from": start.isoformat(), "to": end.isoformat()}
        public = self.call("get", "/availability/calendar", None, params)
        self.assertEqual(public.status_code, 200)
        intervals = public.data["intervals"]
        self.assertEqual([(i["starts_at"][11:16], i["ends_at"][11:16], i["status"]) for i in intervals], [
            ("09:00", "09:15", "CLOSED"), ("09:15", "11:30", "AVAILABLE"),
            ("11:30", "12:00", "BUSY"), ("12:00", "12:45", "AVAILABLE"),
            ("12:45", "13:00", "CLOSED"),
        ])
        self.assertTrue(all(set(i) == {"starts_at", "ends_at", "status"} for i in intervals))
        vet = self.call("get", "/veterinarian/calendar", self.vet_token,
                        {"view": "day", "date": day.isoformat()})
        self.assertEqual(vet.status_code, 200)
        # The same status/timestamp boundary is shared across both calendar APIs.
        self.assertIn(intervals[2], vet.data["intervals"])
        path = "/appointments/" + result.data["id"]
        self.assertEqual(self.call("patch", path, self.vet_token, {
            "starts_at": appointment_end.isoformat(),
            "ends_at": (appointment_end + timedelta(minutes=30)).isoformat(),
        }).status_code, 200)
        moved = self.call("get", "/availability/calendar", None, params).data["intervals"]
        self.assertIn({"starts_at": appointment_end.isoformat(),
                       "ends_at": (appointment_end + timedelta(minutes=30)).isoformat(),
                       "status": "BUSY"}, moved)
        self.assertEqual(self.call("patch", path, self.vet_token, {"status": "CANCELLED"}).status_code, 200)
        self.assertNotIn("BUSY", [i["status"] for i in self.call(
            "get", "/availability/calendar", None, params).data["intervals"]])

    def test_available_blocks_cannot_extend_working_hours(self):
        from clinic.models import CalendarBlock

        start, end = self.start.replace(hour=8), self.start.replace(hour=9)
        data = {"starts_at": start.isoformat(), "ends_at": end.isoformat(), "status": "AVAILABLE"}
        rejected = self.call("post", "/availability/blocks", self.vet_token, data)
        self.assertEqual(rejected.status_code, 409)
        self.assertEqual(rejected.data["code"], "CALENDAR_BLOCK_CONFLICT")
        # Pre-Sprint 4 records are preserved but cannot reopen time.
        legacy = CalendarBlock.objects.create(starts_at=start, ends_at=end, status="AVAILABLE")
        self.assertEqual(self.create(starts_at=start.isoformat(), ends_at=end.isoformat()).status_code, 409)
        public = self.call("get", "/availability/calendar", None, {
            "view": "day", "from": start.isoformat(), "to": end.isoformat()})
        self.assertEqual(public.data["intervals"][0]["status"], "CLOSED")
        legacy.refresh_from_db()
        self.assertEqual(legacy.status, "AVAILABLE")
        path = "/availability/blocks/" + str(legacy.pk)
        self.assertEqual(self.call("patch", path, self.vet_token, {"note": "Retained record"}).status_code, 200)
        self.assertEqual(self.call("patch", path, self.vet_token, {
            "starts_at": (start - timedelta(minutes=15)).isoformat()}).status_code, 409)

    def test_available_block_cannot_bridge_a_working_hours_gap(self):
        self.schedule["periods"] = [
            {"day_of_week": self.start.isoweekday(), "start_time": "09:00", "end_time": "10:15"},
            {"day_of_week": self.start.isoweekday(), "start_time": "10:30", "end_time": "17:00"},
        ]
        self.assertEqual(self.call("put", "/veterinarian/schedule", self.vet_token, self.schedule).status_code, 200)
        data = {"starts_at": self.start.isoformat(), "ends_at": self.end.isoformat(), "status": "AVAILABLE"}
        self.assertEqual(self.call("post", "/availability/blocks", self.vet_token, data).status_code, 409)
        self.assertEqual(self.create().status_code, 409)
        # Adjacent periods are not a gap.
        self.schedule["periods"][1]["start_time"] = "10:15"
        self.assertEqual(self.call("put", "/veterinarian/schedule", self.vet_token, self.schedule).status_code, 200)
        self.assertEqual(self.call("post", "/availability/blocks", self.vet_token, data).status_code, 201)
        self.assertEqual(self.create().status_code, 201)

    def test_rejected_reschedule_preserves_existing_appointment_and_owner_session(self):
        from clinic.models import Appointment

        first = self.create()
        self.assertEqual(first.status_code, 201, first.data)
        path = "/appointments/" + first.data["id"]
        outside = self.start.replace(hour=8)
        rejected = self.call("patch", path, self.vet_token, {
            "starts_at": outside.isoformat(), "ends_at": (outside + timedelta(minutes=30)).isoformat(),
        })
        self.assertEqual(rejected.status_code, 409)
        stored = Appointment.objects.get(pk=first.data["id"])
        self.assertEqual((stored.starts_at, stored.ends_at, stored.status),
                         (self.start, self.end, "CONFIRMED"))
        token = self.owner_token(self.owner, self.owner_temp)
        response = self.call("get", "/availability/calendar", token, {
            "view": "day", "from": self.start.isoformat(), "to": self.end.isoformat()})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["intervals"], [{
            "starts_at": self.start.isoformat(), "ends_at": self.end.isoformat(), "status": "BUSY",
        }])
        self.assertEqual(self.call("get", path, token).status_code, 200)
        self.assertEqual(self.call("get", "/pets", token).status_code, 200)
