"""Pawthy Sprint 4 follow-up. Run with Django's isolated test database."""

from django.core import mail
from django.utils import timezone
from rest_framework.test import APITestCase

from accounts.models import User
from pets.models import MedicalRecord, Observation, Pet


class AcceptanceTests(APITestCase):
    api = "/api/v1"

    def setUp(self):
        self.vet = User.objects.create_user(username="qa-vet", role=User.Role.VET)
        self.a, self.b = [
            User.objects.create_user(username=key, owner_id=key, role=User.Role.OWNER)
            for key in ("QA-A", "QA-B")
        ]
        self.pet_data = dict(
            name="Luna", species_code="CAT", sex="FEMALE",
            date_of_birth="2024-01-01", birth_date_accuracy="ESTIMATED",
            life_stage="YOUNG_ADULT", microchip_status="NO",
        )
        self.visit = dict(visit_date="2025-03-01", visit_type="ROUTINE_CHECKUP")
        self.pet = Pet.objects.create(owner=self.a, **self.pet_data)
        self.other = Pet.objects.create(owner=self.b, **self.pet_data)
        self.record = MedicalRecord.objects.create(
            veterinarian=self.vet, pet=self.pet, diagnosis="Original", **self.visit
        )
        self.entry = Observation.objects.create(
            creator=self.a, pet=self.pet, notes="QA diary", observed_at=timezone.now()
        )
        self.root = f"{self.api}/pets/{self.pet.pk}"
        self.records = self.root + "/medical-records"
        self.detail = f"{self.records}/{self.record.pk}"
        self.diary = self.root + "/observations"
        self.owners = self.api + "/pet-owners"
        self.owner = f"{self.owners}/{self.a.owner_id}"

    def snapshot(self):
        return [
            list(model.objects.order_by("pk").values())
            for model in (Pet, Observation, MedicalRecord)
        ]

    def operations(self):
        entry = f"{self.diary}/{self.entry.pk}"
        for url in (
            self.api + "/species", self.api + "/symptoms", self.api + "/pets",
            self.root, self.diary, self.records, self.owners, self.owner,
            self.owner + "/pets",
        ):
            yield "get", url, {}
        yield "post", self.owners, {"full_name": "QA Owner", "phone_number": "5551112233"}
        yield "post", self.owner + "/temporary-password", {}
        yield "post", self.owner + "/pets", self.pet_data
        yield "patch", self.root, {"name": "Changed"}
        yield "post", self.diary, {"notes": "New"}
        yield "patch", entry, {"notes": "Changed"}
        yield "delete", entry, {}
        yield "post", self.records, self.visit
        yield "patch", self.detail, {"diagnosis": "Changed"}

    def check_gate(self, expected):
        before = self.snapshot()
        accounts = list(User.objects.order_by("pk").values_list("pk", "password"))
        for method, url, data in self.operations():
            with self.subTest(method=method, url=url):
                response = getattr(self.client, method)(url, data, format="json")
                self.assertEqual(response.status_code, expected)
                if expected == 403:
                    self.assertEqual(response.data["code"], "PASSWORD_CHANGE_REQUIRED")
                self.assertNotIn(b"QA diary", response.content)
                self.assertNotIn(b"Original", response.content)
        self.assertEqual(before, self.snapshot())
        self.assertTrue(accounts == list(
            User.objects.order_by("pk").values_list("pk", "password")
        ), "Account membership or password changed")

    def test_anonymous_operations(self):
        self.check_gate(401)

    def test_first_login_gates_and_restores_own_access(self):
        old, new = "Synthetic-Temp!872", "Synthetic-New!984z"
        self.a.set_password(old)
        self.a.must_change_password = True
        self.a.save()

        def login(password):
            response = self.client.post(
                self.api + "/auth/login",
                {"owner_id": self.a.owner_id, "password": password}, format="json",
            )
            self.assertEqual(response.status_code, 200)
            self.client.credentials(HTTP_AUTHORIZATION="Bearer " + response.data["access_token"])

        login(old)
        self.check_gate(403)
        changed = self.client.post(self.api + "/auth/change-password", {
            "current_password": old, "new_password": new, "new_password_confirmation": new,
        }, format="json")
        self.assertEqual(changed.status_code, 204)
        self.assertEqual(self.client.get(self.root).status_code, 401)
        self.client.credentials()
        login(new)
        self.assertEqual(self.client.get(self.root).status_code, 200)
        for url, item in ((self.diary, self.entry), (self.records, self.record)):
            result = self.client.get(url)
            self.assertEqual(result.status_code, 200)
            self.assertEqual([str(x["id"]) for x in result.data["items"]], [str(item.pk)])

    def test_owner_writes_preserve_data(self):
        before = self.snapshot()
        for user in (self.a, self.b):
            self.client.force_authenticate(user=user)
            for method, url, data in (
                ("post", self.owner + "/pets", self.pet_data),
                ("patch", self.root, {"name": "Changed"}),
                ("post", self.records, self.visit),
                ("patch", self.detail, {"diagnosis": "Changed"}),
                ("delete", self.detail, {}),
            ):
                with self.subTest(user=user.owner_id, method=method, url=url):
                    result = getattr(self.client, method)(url, data, format="json")
                    # The clinical detail route implements PATCH only.
                    if method == "delete":
                        self.assertIn(result.status_code, (403, 405))
                    else:
                        self.assertEqual(result.status_code, 403)
                    self.assertEqual(before, self.snapshot())

    def test_vet_can_create_pet_and_clinical_record(self):
        self.client.force_authenticate(user=self.vet)
        created = self.client.post(self.owner + "/pets", {
            **self.pet_data, "name": "Max", "species_code": "DOG",
        }, format="json")
        self.assertEqual(created.status_code, 201)
        pet = Pet.objects.get(pk=created.data["id"], owner=self.a)
        visit = self.client.post(
            f"{self.api}/pets/{pet.pk}/medical-records", self.visit, format="json"
        )
        self.assertEqual(visit.status_code, 201)
        self.assertTrue(MedicalRecord.objects.filter(
            pk=visit.data["id"], veterinarian=self.vet, pet=pet
        ).exists())

    def test_foreign_clinical_history_and_mismatched_record(self):
        own = MedicalRecord.objects.create(
            pet=self.other, veterinarian=self.vet, **self.visit
        )
        path = f"{self.api}/pets/{self.other.pk}/medical-records"
        self.client.force_authenticate(user=self.b)
        result = self.client.get(path)
        self.assertEqual(result.status_code, 200)
        self.assertEqual([str(x["id"]) for x in result.data["items"]], [str(own.pk)])
        foreign = self.client.get(self.records)
        self.assertEqual(foreign.status_code, 404)
        self.assertNotIn(b"Original", foreign.content)
        before = self.snapshot()
        for url in (self.detail, f"{path}/{self.record.pk}"):
            result = self.client.patch(url, {"diagnosis": "Changed"}, format="json")
            self.assertEqual(result.status_code, 403)
            self.assertEqual(before, self.snapshot())

    def test_temporary_password_not_redisclosed(self):
        self.client.force_authenticate(user=self.vet)
        created = self.client.post(self.owners, {
            "full_name": "QA Owner", "phone_number": "5551112233",
            "email": "qa-followup@example.com",
        }, format="json")
        self.assertEqual(created.status_code, 201)
        secret = created.data["temporary_password"]
        key = created.data["owner"]["id"]
        account = User.objects.get(owner_id=key)
        self.assertTrue(secret and account.check_password(secret))
        self.assertTrue(account.password != secret)
        for path in (self.owners, f"{self.owners}/{key}"):
            result = self.client.get(path)
            self.assertEqual(result.status_code, 200)
            self.assertTrue(secret.encode() not in result.content)
            self.assertNotIn(b'"temporary_password":', result.content)
        self.assertEqual(len(mail.outbox), 0)
