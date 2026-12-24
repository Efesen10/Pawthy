"""Owner/private media and lifecycle acceptance API tests (synthetic fixtures)."""
from datetime import timedelta
from io import BytesIO

from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils import timezone
from PIL import Image
from rest_framework.test import APITestCase

from accounts.models import User
from pets.catalogues import CLINIC_TZ
from pets.models import MedicalRecord, MedicalRecordLifecycleEvent, Observation, Pet, PersonalPhoto
from vaccinations.models import Vaccination


class FinalLifecycleTests(APITestCase):
    def setUp(self):
        self.owner = User.objects.create_user(username="theowner", owner_id="OWN-101010")
        self.other = User.objects.create_user(username="otherowner", owner_id="OWN-202020")
        self.vet = User.objects.create_user(username="myvet", role=User.Role.VET)
        self.today = timezone.localdate(timezone=CLINIC_TZ)
        self.pet = self.make_pet(self.owner)
        self.otherpet = self.make_pet(self.other)
        self.root = f"/api/v1/pets/{self.pet.pk}"
        self.record = MedicalRecord.objects.create(pet=self.pet, veterinarian=self.vet,
            visit_date=self.today, visit_type="ROUTINE_CHECKUP", diagnosis="Clinical data")
        self.diary = Observation.objects.create(pet=self.pet, creator=self.owner, notes="Owner diary")

    def make_pet(self, owner):
        return Pet.objects.create(owner=owner, name="Pet", species_code="CAT",
            date_of_birth=self.today, birth_date_accuracy="EXACT", sex="UNKNOWN",
            life_stage="KITTEN", microchip_status="NO")

    def auth(self, user):
        self.client.force_authenticate(user=user)

    def file(self, color="red"):
        buf = BytesIO()
        Image.new("RGB", (10, 12), color).save(buf, format="PNG")
        return SimpleUploadedFile("test.png", buf.getvalue(), content_type="image/png")

    def test_private_notes_and_official_fields(self):
        self.auth(self.owner)
        self.assertEqual(self.client.patch(self.root+"/personal-details",
            {"personal_notes": "private"}, format="json").status_code, 200)
        self.assertEqual(self.client.get(self.root+"/personal-details").data, {"personal_notes": "private"})
        self.assertNotIn("personal_notes", self.client.get(self.root).data)
        self.assertEqual(self.client.patch(self.root+"/personal-details",
            {"personal_notes": "changed", "name": "forbidden"}, format="json").status_code, 422)
        self.auth(self.other)
        self.assertEqual(self.client.get(self.root+"/personal-details").status_code, 404)
        self.auth(self.vet)
        self.assertEqual(self.client.get(self.root+"/personal-details").status_code, 403)
        self.assertNotIn("personal_notes", self.client.get(self.root).data)

    def test_photo_upload_download_and_isolation(self):
        self.auth(self.owner)
        upload = self.client.post(self.root+"/photos", {"image": self.file()}, format="multipart")
        self.assertEqual(upload.status_code, 201, upload.data)
        path = self.root+"/photos/"+upload.data["id"]
        self.assertEqual(len(self.client.get(self.root+"/photos").data), 1)
        response = self.client.get(path)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "image/jpeg")
        self.assertEqual(response["Cache-Control"], "private, no-store")
        self.assertEqual(self.client.post(self.root+"/photos", {"image": SimpleUploadedFile("bad.png", b"not image")}, format="multipart").status_code, 422)
        self.auth(self.other)
        self.assertEqual(self.client.get(path).status_code, 404)
        self.assertEqual(self.client.delete(path).status_code, 404)
        self.auth(self.vet)
        self.assertEqual(self.client.get(path).status_code, 403)
        self.assertEqual(self.client.get(self.root+"/photos").status_code, 403)
        self.auth(None)
        self.assertEqual(self.client.get(path).status_code, 401)
        self.auth(self.owner)
        self.assertEqual(self.client.delete(path).status_code, 204)
        self.assertEqual(PersonalPhoto.objects.count(), 0)

    def test_official_photo_vet_only_owner_read(self):
        path = self.root+"/clinical-photo"
        self.auth(self.owner)
        self.assertEqual(self.client.put(path, {"image": self.file()}, format="multipart").status_code, 403)
        self.auth(self.vet)
        r = self.client.put(path, {"image": self.file()}, format="multipart")
        self.assertEqual(r.status_code, 200, r.data)
        self.assertTrue(r.data["clinical_photo_url"].endswith(path))
        before = self.client.get(path).content
        self.assertEqual(self.client.put(path, {"image": self.file("blue")}, format="multipart").status_code, 200)
        self.assertNotEqual(before, self.client.get(path).content)
        self.auth(self.owner)
        self.assertEqual(self.client.get(path).status_code, 200)
        self.assertEqual(self.client.delete(path).status_code, 403)
        self.auth(self.other)
        self.assertEqual(self.client.get(path).status_code, 404)
        self.auth(self.vet)
        self.assertEqual(self.client.delete(path).status_code, 204)
        self.assertEqual(self.client.get(path).status_code, 404)

    def test_archive_restore_and_birthday_keep_clinical_status_and_history(self):
        self.auth(self.owner)
        self.assertTrue(self.client.get(self.root).data["birthday_today"])
        vaccine = Vaccination.objects.create(pet=self.pet, veterinarian=self.vet,
            vaccine_name="Synthetic", administration_date=self.today,
            reminder_due_date=self.today+timedelta(days=7), reminder_state=Vaccination.ACTIVE)
        self.assertEqual(len(self.client.get("/api/v1/vaccination-reminders").data["items"]), 1)
        self.assertEqual(self.client.patch(self.root+"/archive", {"archived": True}, format="json").status_code, 200)
        self.assertEqual(len(self.client.get("/api/v1/pets").data["items"]), 0)
        self.assertEqual(len(self.client.get("/api/v1/pets?include_archived=true").data["items"]), 1)
        self.assertEqual(self.client.get("/api/v1/vaccination-reminders").data["items"], [])
        self.assertFalse(self.client.get(self.root).data["birthday_today"])
        self.auth(self.other)
        self.assertEqual(self.client.patch(self.root+"/archive", {"archived": False}, format="json").status_code, 404)
        self.auth(self.vet)
        self.assertEqual(self.client.patch(self.root+"/archive", {"archived": False}, format="json").status_code, 403)
        self.assertEqual(len(self.client.get("/api/v1/vaccination-reminders").data["items"]), 1)
        self.assertEqual(self.client.patch(self.root, {"clinical_status": "DECEASED"}, format="json").status_code, 200)
        self.auth(self.owner)
        self.assertEqual(self.client.patch(self.root+"/archive", {"archived": False}, format="json").status_code, 200)
        self.pet.refresh_from_db()
        self.assertEqual(self.pet.clinical_status, "DECEASED")
        self.assertFalse(self.pet.archived_by_owner)
        self.assertFalse(self.client.get(self.root).data["birthday_today"])
        self.assertEqual(self.client.get("/api/v1/vaccination-reminders").data["items"], [])
        self.assertEqual(len(self.client.get("/api/v1/vaccination-reminders?status=DISCONTINUED").data["items"]), 1)
        self.assertTrue(Vaccination.objects.filter(pk=vaccine.pk).exists())
        self.assertTrue(Observation.objects.filter(pk=self.diary.pk).exists())
        self.assertTrue(MedicalRecord.objects.filter(pk=self.record.pk).exists())

    def test_estimated_birth_date_has_no_exact_birthday(self):
        self.pet.birth_date_accuracy = "ESTIMATED"
        self.pet.save()
        self.auth(self.owner)
        self.assertFalse(self.client.get(self.root).data["birthday_today"])

    def test_soft_delete_restore_with_audit_and_permissions(self):
        records = self.root+"/medical-records"
        detail = records+"/"+str(self.record.pk)
        self.auth(self.owner)
        self.assertEqual(self.client.delete(detail).status_code, 403)
        self.assertEqual(self.client.get(records+"/deleted").status_code, 403)
        self.assertEqual(self.client.post(detail+"/restore").status_code, 403)
        self.auth(self.vet)
        self.assertEqual(self.client.delete(f"/api/v1/pets/{self.otherpet.pk}/medical-records/{self.record.pk}").status_code, 404)
        self.assertEqual(self.client.delete(detail).status_code, 204)
        self.assertEqual(self.client.delete(detail).status_code, 204)
        self.assertEqual(self.client.get(records).data["items"], [])
        deleted = self.client.get(records+"/deleted").data["items"]
        self.assertEqual(len(deleted), 1)
        self.assertIsNotNone(deleted[0]["deleted_at"])
        self.auth(self.owner)
        self.assertEqual(self.client.get(records).data["items"], [])
        self.auth(self.vet)
        self.assertEqual(self.client.post(detail+"/restore").status_code, 200)
        self.assertEqual(self.client.post(detail+"/restore").status_code, 200)
        self.assertEqual(self.client.get(records+"/deleted").data["items"], [])
        self.auth(self.owner)
        self.assertEqual(len(self.client.get(records).data["items"]), 1)
        self.assertEqual(list(MedicalRecordLifecycleEvent.objects.filter(record=self.record).order_by("pk").values_list("action", flat=True)), ["DELETED", "RESTORED"])
