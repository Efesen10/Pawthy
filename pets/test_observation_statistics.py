from datetime import datetime, timedelta

from rest_framework.test import APITestCase

from accounts.test_helpers import ApiHelpers
from pets.catalogues import CLINIC_TZ
from pets.models import Observation


class ObservationStatisticsTests(ApiHelpers, APITestCase):
    def setUp(self):
        self.setup_clinic()
        self.owner_session = self.owner_token(self.owner, self.owner_temp)
        self.other_session = self.owner_token(self.other_owner, self.other_temp)
        self.other_pet = self.make_pet(self.other_owner, "Other")
        self.start = datetime.combine(self.today - timedelta(days=6), datetime.min.time(), CLINIC_TZ)
        self.second = self.start + timedelta(days=1)
        self.third = self.start + timedelta(days=2)
        self.path = f"/pets/{self.pet.pk}/observation-statistics"
        self.params = {
            "from_date": self.start.date().isoformat(),
            "to_date": (self.start + timedelta(days=3)).date().isoformat(),
        }

    def add(self, stamp, codes=(), normal=False, note="", pet=None):
        pet = pet or self.pet
        return Observation.objects.create(
            pet=pet, creator=pet.owner, observed_at=stamp,
            observations=[{"category": "DIGESTIVE", "symptom_code": code} for code in codes],
            normal_no_concerns=normal, notes=note,
        )

    def fetch(self, token=None, path=None, params=None):
        return self.call("get", path or self.path, token, self.params if params is None else params)

    def test_distinct_clinic_days_no_implicit_healthy_days(self):
        self.add(self.start - timedelta(seconds=1), ["VOMITING"])  # excluded
        self.add(self.start, ["VOMITING", "VOMITING", "DIARRHEA"])
        self.add(self.start + timedelta(hours=10), ["VOMITING"])
        self.add(self.start + timedelta(hours=23, minutes=59), normal=True)
        self.add(self.second, ["VOMITING"])  # UTC date differs, clinic day changes
        self.add(self.third, note="Note only")
        self.add(self.start, ["DIARRHEA"], pet=self.other_pet)
        self.add(self.start + timedelta(days=4), ["DIARRHEA"])  # excluded
        result = self.fetch(self.owner_session)
        self.assertEqual(result.status_code, 200, result.data)
        data = result.data
        self.assertEqual(data["pet_id"], str(self.pet.pk))
        self.assertEqual({r["symptom_code"]: r["count"] for r in data["symptom_frequency"]},
                         {"VOMITING": 2, "DIARRHEA": 1})
        self.assertEqual(len(data["symptom_timeline"]), 3)
        self.assertTrue(all(row["reported_count"] == 1 for row in data["symptom_timeline"]))
        self.assertEqual(data["observed_days"], [
            self.start.date().isoformat(), self.second.date().isoformat(), self.third.date().isoformat()])
        self.assertEqual(data["normal_days"], [self.start.date().isoformat()])
        self.assertEqual(self.fetch(self.vet_token).data, data)

    def test_role_and_object_isolation_empty_results(self):
        self.add(self.start, ["VOMITING"])
        self.assertEqual(self.fetch().status_code, 401)
        self.assertEqual(self.fetch(self.other_session).status_code, 404)
        other_path = f"/pets/{self.other_pet.pk}/observation-statistics"
        empty = self.fetch(self.other_session, path=other_path)
        self.assertEqual(empty.status_code, 200)
        for key in ("symptom_frequency", "symptom_timeline", "observed_days", "normal_days"):
            self.assertEqual(empty.data[key], [])
        self.assertEqual(self.call("post", self.path, self.vet_token, {}).status_code, 403)
        self.assertEqual(self.call("post", self.path, self.owner_session, {}).status_code, 403)

    def test_required_valid_ordered_date_bounds(self):
        for params in ({}, {"from_date": self.params["from_date"]},
                       {"from_date": "invalid", "to_date": self.params["to_date"]},
                       {"from_date": self.params["to_date"], "to_date": self.params["from_date"]},
                       {"from_date": "0001-01-01", "to_date": "0001-01-02"}):
            with self.subTest(params=params):
                self.assertEqual(self.fetch(self.owner_session, params=params).status_code, 400)

    def test_statistics_refresh_after_owner_create_edit_delete(self):
        url = f"/pets/{self.pet.pk}/observations"
        created = self.call("post", url, self.owner_session, {
            "observed_at": self.start.isoformat(),
            "observations": [{"category": "DIGESTIVE", "symptom_code": "VOMITING"}],
        })
        self.assertEqual(created.status_code, 201, created.data)
        self.assertEqual(self.fetch(self.owner_session).data["symptom_frequency"][0]["count"], 1)
        detail = url + "/" + created.data["id"]
        edit = self.call("patch", detail, self.owner_session, {
            "observations": [], "normal_no_concerns": True,
        })
        self.assertEqual(edit.status_code, 200, edit.data)
        updated = self.fetch(self.owner_session).data
        self.assertEqual(updated["symptom_timeline"], [])
        self.assertEqual(updated["normal_days"], [self.start.date().isoformat()])
        self.assertEqual(self.call("delete", detail, self.owner_session).status_code, 204)
        self.assertEqual(self.fetch(self.owner_session).data["observed_days"], [])
