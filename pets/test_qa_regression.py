from datetime import date, timedelta

from django.test import SimpleTestCase
from django.utils import timezone
from rest_framework.test import APITestCase

from accounts.models import User
from pets.models import MedicalRecord, Observation, Pet
from pets.serializers import (
    MedicalRecordInputSerializer,
    ObservationSerializer,
    PetSerializer,
)


def pet_payload():
    return {
        "name": "Synthetic Luna",
        "species_code": "CAT",
        "sex": "FEMALE",
        "date_of_birth": "2024-01-01",
        "birth_date_accuracy": "ESTIMATED",
        "life_stage": "YOUNG_ADULT",
        "microchip_status": "NO",
    }


class PetSerializerUnitTests(SimpleTestCase):

    def test_required_identity_fields(self):
        for field in pet_payload():
            with self.subTest(field=field):
                payload = pet_payload()
                payload.pop(field)

                serializer = PetSerializer(data=payload)

                self.assertFalse(serializer.is_valid())
                self.assertIn(field, serializer.errors)

    def test_breed_is_optional(self):
        serializer = PetSerializer(data=pet_payload())

        self.assertTrue(
            serializer.is_valid(),
            serializer.errors,
        )

    def test_microchip_number_required_when_yes(self):
        payload = pet_payload()
        payload["microchip_status"] = "YES"

        serializer = PetSerializer(data=payload)

        self.assertFalse(serializer.is_valid())
        self.assertIn("microchip_number", serializer.errors)

    def test_valid_microchip_number_is_accepted(self):
        payload = pet_payload()
        payload["microchip_status"] = "YES"
        payload["microchip_number"] = "123456789012345"

        serializer = PetSerializer(data=payload)

        self.assertTrue(
            serializer.is_valid(),
            serializer.errors,
        )

    def test_future_birth_date_is_rejected(self):
        payload = pet_payload()
        payload["date_of_birth"] = (
            timezone.now() + timedelta(days=2)
        ).date().isoformat()

        serializer = PetSerializer(data=payload)

        self.assertFalse(serializer.is_valid())
        self.assertIn("date_of_birth", serializer.errors)


class ObservationSerializerUnitTests(SimpleTestCase):

    def test_combined_symptom_and_note_is_valid(self):
        serializer = ObservationSerializer(data={
            "notes": "Synthetic observation",
            "observations": [{
                "category": "DIGESTIVE",
                "symptom_code": "DIARRHEA",
            }],
        })

        self.assertTrue(
            serializer.is_valid(),
            serializer.errors,
        )

    def test_empty_observation_is_invalid(self):
        for payload in ({}, {"notes": " "}):
            with self.subTest(payload=payload):
                serializer = ObservationSerializer(data=payload)

                self.assertFalse(serializer.is_valid())

    def test_normal_cannot_include_symptoms(self):
        serializer = ObservationSerializer(data={
            "normal_no_concerns": True,
            "observations": [{
                "category": "DIGESTIVE",
                "symptom_code": "DIARRHEA",
            }],
        })

        self.assertFalse(serializer.is_valid())
        self.assertIn("observations", serializer.errors)

    def test_default_observation_time(self):
        before = timezone.now()

        serializer = ObservationSerializer(data={
            "notes": "Synthetic note",
        })

        self.assertTrue(
            serializer.is_valid(),
            serializer.errors,
        )

        after = timezone.now()
        observed = serializer.validated_data["observed_at"]

        self.assertLessEqual(before, observed)
        self.assertLessEqual(observed, after)


class MedicalRecordSerializerUnitTests(SimpleTestCase):

    def test_required_visit_fields_independently(self):
        valid = {
            "visit_date": "2025-01-01",
            "visit_type": "ROUTINE_CHECKUP",
        }

        for field in valid:
            with self.subTest(field=field):
                payload = valid.copy()
                payload.pop(field)

                serializer = MedicalRecordInputSerializer(
                    data=payload,
                )

                self.assertFalse(serializer.is_valid())
                self.assertIn(field, serializer.errors)

    def test_optional_clinical_fields_can_be_omitted(self):
        serializer = MedicalRecordInputSerializer(data={
            "visit_date": "2025-01-01",
            "visit_type": "ROUTINE_CHECKUP",
        })

        self.assertTrue(
            serializer.is_valid(),
            serializer.errors,
        )


class PetQARegressionTests(APITestCase):

    def setUp(self):
        self.vet = User.objects.create_user(
            username="qa-vet",
            role=User.Role.VET,
        )

        self.owner_a = User.objects.create_user(
            username="qa-owner-a",
            owner_id="QA-A",
            role=User.Role.OWNER,
        )

        self.owner_b = User.objects.create_user(
            username="qa-owner-b",
            owner_id="QA-B",
            role=User.Role.OWNER,
        )

        self.pet_a = Pet.objects.create(
            owner=self.owner_a,
            **pet_payload(),
        )

        self.pet_b = Pet.objects.create(
            owner=self.owner_b,
            **pet_payload(),
        )

        self.path_a = f"/api/v1/pets/{self.pet_a.pk}"
        self.path_b = f"/api/v1/pets/{self.pet_b.pk}"

    def test_multiple_pets_keep_same_owner_id(self):
        self.client.force_authenticate(user=self.vet)

        path = "/api/v1/pet-owners/QA-A/pets"

        first = self.client.post(
            path,
            pet_payload(),
            format="json",
        )

        second = self.client.post(
            path,
            {**pet_payload(), "name": "Synthetic Milo"},
            format="json",
        )

        self.assertEqual(first.status_code, 201)
        self.assertEqual(second.status_code, 201)
        self.assertNotEqual(first.data["id"], second.data["id"])

        self.owner_a.refresh_from_db()

        self.assertEqual(self.owner_a.owner_id, "QA-A")

        self.assertEqual(
            Pet.objects.filter(owner=self.owner_a).count(),
            3,
        )

    def test_bidirectional_owner_isolation(self):
        for owner, own, foreign in (
            (self.owner_a, self.pet_a, self.pet_b),
            (self.owner_b, self.pet_b, self.pet_a),
        ):
            with self.subTest(owner=owner.owner_id):
                self.client.force_authenticate(user=owner)

                response = self.client.get("/api/v1/pets")

                self.assertEqual(response.status_code, 200)
                self.assertEqual(
                    [item["id"] for item in response.data["items"]],
                    [str(own.pk)],
                )

                for suffix in (
                    "",
                    "/observations",
                    "/medical-records",
                ):
                    response = self.client.get(
                        f"/api/v1/pets/{own.pk}{suffix}"
                    )
                    self.assertEqual(response.status_code, 200)

                    response = self.client.get(
                        f"/api/v1/pets/{foreign.pk}{suffix}"
                    )
                    self.assertEqual(response.status_code, 404)

    def test_denied_pet_edit_preserves_identity(self):
        self.client.force_authenticate(user=self.owner_a)

        original_name = self.pet_a.name

        response = self.client.patch(
            self.path_a,
            {"name": "Unauthorized change"},
            format="json",
        )

        self.assertEqual(response.status_code, 403)

        self.pet_a.refresh_from_db()

        self.assertEqual(self.pet_a.name, original_name)

    def test_foreign_observation_has_no_side_effects(self):
        self.client.force_authenticate(user=self.owner_b)

        before = Observation.objects.count()

        response = self.client.post(
            self.path_a + "/observations",
            {"notes": "Unauthorized observation"},
            format="json",
        )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(Observation.objects.count(), before)

    def test_same_day_observations_are_persisted(self):
        self.client.force_authenticate(user=self.owner_a)

        path = self.path_a + "/observations"
        observed_at = (
            timezone.now() - timedelta(minutes=5)
        ).isoformat()

        first = self.client.post(
            path,
            {
                "notes": "First synthetic note",
                "observed_at": observed_at,
            },
            format="json",
        )

        second = self.client.post(
            path,
            {
                "notes": "Second synthetic note",
                "observed_at": observed_at,
            },
            format="json",
        )

        self.assertEqual(first.status_code, 201)
        self.assertEqual(second.status_code, 201)
        self.assertNotEqual(first.data["id"], second.data["id"])

        self.assertEqual(
            Observation.objects.filter(
                pet=self.pet_a,
                creator=self.owner_a,
            ).count(),
            2,
        )

    def test_vet_cannot_modify_owner_observation(self):
        observation = Observation.objects.create(
            pet=self.pet_a,
            creator=self.owner_a,
            notes="Original synthetic note",
            observed_at=timezone.now(),
        )

        self.client.force_authenticate(user=self.vet)

        path = (
            self.path_a
            + f"/observations/{observation.pk}"
        )

        response = self.client.patch(
            path,
            {"notes": "Unauthorized change"},
            format="json",
        )

        self.assertEqual(response.status_code, 403)

        response = self.client.delete(path)

        self.assertEqual(response.status_code, 403)

        observation.refresh_from_db()

        self.assertEqual(
            observation.notes,
            "Original synthetic note",
        )

    def test_clinical_and_diary_records_remain_separate(self):
        self.client.force_authenticate(user=self.owner_a)

        before = MedicalRecord.objects.count()

        response = self.client.post(
            self.path_a + "/medical-records",
            {
                "visit_date": "2025-01-01",
                "visit_type": "ROUTINE_CHECKUP",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 403)

        response = self.client.post(
            self.path_a + "/observations",
            {"notes": "Synthetic diary entry"},
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(MedicalRecord.objects.count(), before)

        self.assertEqual(
            Observation.objects.filter(pet=self.pet_a).count(),
            1,
        )

    def test_minimal_clinical_record_persistence(self):
        self.client.force_authenticate(user=self.vet)

        response = self.client.post(
            self.path_a + "/medical-records",
            {
                "visit_date": "2025-01-01",
                "visit_type": "ROUTINE_CHECKUP",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201)

        record = MedicalRecord.objects.get(
            pk=response.data["id"],
        )

        self.assertEqual(record.pet, self.pet_a)
        self.assertEqual(record.veterinarian, self.vet)
        self.assertEqual(record.diagnosis, "")
        self.assertEqual(record.treatment, "")
        self.assertEqual(record.prescribed_medication, "")

    def test_empty_clinical_history_response(self):
        self.client.force_authenticate(user=self.owner_a)

        response = self.client.get(
            self.path_a + "/medical-records"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.data,
            {"items": [], "next_cursor": None},
        )


    def test_cross_owner_observation_mutations(self):
        for owner, own, foreign, creator in (
            (self.owner_a, self.pet_a, self.pet_b, self.owner_b),
            (self.owner_b, self.pet_b, self.pet_a, self.owner_a),
        ):
            with self.subTest(owner=owner.owner_id):
                entry = Observation.objects.create(
                    pet=foreign,
                    creator=creator,
                    notes="Protected observation",
                    observed_at=timezone.now(),
                )

                self.client.force_authenticate(user=owner)

                for pet in (own, foreign):
                    path = (
                        f"/api/v1/pets/{pet.pk}"
                        f"/observations/{entry.pk}"
                    )

                    response = self.client.patch(
                        path,
                        {"notes": "Unauthorized update"},
                        format="json",
                    )
                    self.assertEqual(response.status_code, 404)

                    response = self.client.delete(path)
                    self.assertEqual(response.status_code, 404)

                entry.refresh_from_db()
                self.assertEqual(entry.notes, "Protected observation")
                self.assertEqual(entry.pet_id, foreign.pk)
                self.assertEqual(entry.creator_id, creator.pk)

    def test_cross_owner_clinical_mutations(self):
        for owner, own, foreign in (
            (self.owner_a, self.pet_a, self.pet_b),
            (self.owner_b, self.pet_b, self.pet_a),
        ):
            with self.subTest(owner=owner.owner_id):
                self.client.force_authenticate(user=self.vet)

                response = self.client.post(
                    f"/api/v1/pets/{foreign.pk}/medical-records",
                    {
                        "visit_date": "2025-01-01",
                        "visit_type": "ROUTINE_CHECKUP",
                    },
                    format="json",
                )
                self.assertEqual(response.status_code, 201)

                record = MedicalRecord.objects.get(
                    pk=response.data["id"]
                )
                before = MedicalRecord.objects.count()

                self.client.force_authenticate(user=owner)

                for pet in (own, foreign):
                    path = (
                        f"/api/v1/pets/{pet.pk}"
                        f"/medical-records/{record.pk}"
                    )

                    response = self.client.patch(
                        path,
                        {"diagnosis": "Unauthorized diagnosis"},
                        format="json",
                    )
                    self.assertEqual(response.status_code, 403)

                record.refresh_from_db()
                self.assertEqual(record.diagnosis, "")
                self.assertEqual(record.pet_id, foreign.pk)
                self.assertEqual(MedicalRecord.objects.count(), before)

    def test_populated_histories_are_owner_isolated(self):
        self.client.force_authenticate(user=self.vet)

        for pet in (self.pet_a, self.pet_b):
            response = self.client.post(
                f"/api/v1/pets/{pet.pk}/medical-records",
                {
                    "visit_date": "2025-01-01",
                    "visit_type": "ROUTINE_CHECKUP",
                },
                format="json",
            )
            self.assertEqual(response.status_code, 201)

            Observation.objects.create(
                pet=pet,
                creator=pet.owner,
                notes="Private owner observation",
                observed_at=timezone.now(),
            )

        for owner, own, foreign in (
            (self.owner_a, self.pet_a, self.pet_b),
            (self.owner_b, self.pet_b, self.pet_a),
        ):
            with self.subTest(owner=owner.owner_id):
                self.client.force_authenticate(user=owner)

                for suffix, model in (
                    ("observations", Observation),
                    ("medical-records", MedicalRecord),
                ):
                    response = self.client.get(
                        f"/api/v1/pets/{own.pk}/{suffix}"
                    )
                    self.assertEqual(response.status_code, 200)

                    expected = model.objects.get(pet=own)

                    self.assertEqual(
                        [item["id"] for item in response.data["items"]],
                        [str(expected.pk)],
                    )

                    response = self.client.get(
                        f"/api/v1/pets/{foreign.pk}/{suffix}"
                    )
                    self.assertEqual(response.status_code, 404)