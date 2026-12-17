from rest_framework.test import APITestCase

from accounts.models import User
from pets.models import Pet, MedicalRecord, Observation


class Sprint4IntegrationTests(APITestCase):

    def setUp(self):
        self.vet = User.objects.create_user(
            username="integration-vet",
            role=User.Role.VET,
        )

        self.owner = User.objects.create_user(
            username="integration-owner",
            owner_id="OWN-000001",
            role=User.Role.OWNER,
        )

        self.other_owner = User.objects.create_user(
            username="integration-owner2",
            owner_id="OWN-000002",
            role=User.Role.OWNER,
        )

        self.pet = Pet.objects.create(
            owner=self.owner,
            name="Mia",
            species_code="CAT",
            sex="FEMALE",
            date_of_birth="2023-05-10",
            birth_date_accuracy="EXACT",
            life_stage="YOUNG_ADULT",
            microchip_status="NO",
        )

        self.base_url = f"/api/v1/pets/{self.pet.pk}"
        self.records_url = self.base_url + "/medical-records"
        self.observations_url = self.base_url + "/observations"

    def create_clinical_record(self):
        self.client.force_authenticate(user=self.vet)

        response = self.client.post(
            self.records_url,
            {
                "visit_date": "2025-01-01",
                "visit_type": "ROUTINE_CHECKUP",
                "diagnosis": "Mild gastritis.",
                "treatment": "Clinical monitoring.",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        return response.data["id"]

    def create_observation(self):
        self.client.force_authenticate(user=self.owner)

        response = self.client.post(
            self.observations_url,
            {
                "notes": "Reduced appetite.",
                "observations": [
                    {
                        "category": "DIGESTIVE",
                        "symptom_code": "VOMITING",
                    }
                ],
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        return response.data["id"]

    # INT-01: Veterinarian to owner clinical record visibility
    def test_clinical_record_visible_to_owner(self):
        record_id = self.create_clinical_record()

        record = MedicalRecord.objects.get(pk=record_id)

        self.assertEqual(record.pet, self.pet)
        self.assertEqual(record.veterinarian, self.vet)
        self.assertEqual(record.diagnosis, "Mild gastritis.")

        self.client.force_authenticate(user=self.owner)
        response = self.client.get(self.records_url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data["items"]), 1)
        self.assertEqual(
            str(response.data["items"][0]["id"]),
            str(record_id),
        )

    # INT-02: Cross-owner data isolation
    def test_other_owner_cannot_access_private_records(self):
        self.create_clinical_record()
        self.create_observation()

        self.client.force_authenticate(user=self.other_owner)

        for url in (self.records_url, self.observations_url):
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 404)

    # INT-03: Complete observation lifecycle
    def test_owner_observation_lifecycle(self):
        observation_id = self.create_observation()
        detail_url = f"{self.observations_url}/{observation_id}"

        response = self.client.get(self.observations_url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data["items"]), 1)

        response = self.client.patch(
            detail_url,
            {"notes": "Appetite improved."},
            format="json",
        )

        self.assertEqual(response.status_code, 200)

        observation = Observation.objects.get(pk=observation_id)
        self.assertEqual(observation.notes, "Appetite improved.")
        self.assertEqual(observation.creator, self.owner)

        response = self.client.delete(detail_url)
        self.assertEqual(response.status_code, 204)

        response = self.client.get(self.observations_url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["items"], [])

    # INT-04: Veterinarian read-only permissions
    def test_veterinarian_observation_permissions(self):
        observation_id = self.create_observation()
        detail_url = f"{self.observations_url}/{observation_id}"

        self.client.force_authenticate(user=self.vet)

        response = self.client.get(self.observations_url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data["items"]), 1)

        response = self.client.post(
            self.observations_url,
            {"notes": "Unauthorized creation."},
            format="json",
        )
        self.assertEqual(response.status_code, 403)

        response = self.client.patch(
            detail_url,
            {"notes": "Unauthorized update."},
            format="json",
        )
        self.assertEqual(response.status_code, 403)

        response = self.client.delete(detail_url)
        self.assertEqual(response.status_code, 403)

        observation = Observation.objects.get(pk=observation_id)
        self.assertEqual(observation.notes, "Reduced appetite.")
        self.assertEqual(Observation.objects.count(), 1)