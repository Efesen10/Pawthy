"""Clinical ordering and detail-dialog checks on run_final.py's isolated server.

The ordering contract tested here is visit date descending, then the API's
UUID-descending tie break in both portals. It is not an assertion about the
creation time of same-day records, which the clinical API does not expose.
"""

import os
import unittest
from datetime import timedelta
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


BASE_URL = "http://localhost:8001/frontend"
MIA_ID = "11111111-1111-4111-8111-111111111111"
PREFIX = "QA record order"
LOW_ID = "b9ad0000-0000-4000-8000-000000000001"
HIGH_ID = "b9ad0000-0000-4000-8000-000000000002"
OLDER_ID = "b9ad0000-0000-4000-8000-000000000003"
VACCINE_ID = "b9ad0000-0000-4000-8000-000000000010"
EXPECTED_IDS = [HIGH_ID, LOW_ID, OLDER_ID]
EXPECTED_LABELS = [PREFIX + " high", PREFIX + " low", PREFIX + " older"]


@unittest.skipUnless(
    os.getenv("APP_ENV") == "test" and os.getenv("TEST_PASSWORD"),
    "Use e2e/run_final.py with its disposable database and seeded server.",
)
class FinalRecordOrder(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from django.utils import timezone

        from accounts.models import User
        from pets.catalogues import CLINIC_TZ
        from pets.models import MedicalRecord, Pet
        from vaccinations.models import Vaccination

        cls.record_ids = []
        cls.vaccine_ids = []

        def remove_fixtures():
            Vaccination.objects.filter(pk__in=cls.vaccine_ids).delete()
            MedicalRecord.objects.filter(pk__in=cls.record_ids).delete()

        # Registered before Playwright: its browser and event loop close first.
        cls.addClassCleanup(remove_fixtures)
        mia = Pet.objects.get(pk=MIA_ID)
        vet = User.objects.get(email="vet@example.com")
        cls.today = timezone.localdate(timezone=CLINIC_TZ)
        cls.old_date = cls.today - timedelta(days=1)
        cls.vaccine_date = cls.today - timedelta(days=5)
        cls.vaccine_due = cls.today + timedelta(days=5)
        for record_id, diagnosis, visit_date in (
            (LOW_ID, PREFIX + " low", cls.today),
            (HIGH_ID, PREFIX + " high", cls.today),
            (OLDER_ID, PREFIX + " older", cls.old_date),
        ):
            record = MedicalRecord.objects.create(
                id=record_id,
                pet=mia,
                veterinarian=vet,
                visit_date=visit_date,
                visit_type="ROUTINE_CHECKUP",
                reason_for_visit="QA clinical reason",
                clinical_findings="QA clinical findings",
                diagnosis=diagnosis,
                treatment="QA treatment",
                prescribed_medication="QA medication",
                additional_clinical_notes="QA clinical notes",
            )
            cls.record_ids.append(str(record.pk))
        vaccine = Vaccination.objects.create(
            id=VACCINE_ID,
            pet=mia,
            veterinarian=vet,
            vaccine_name="QA detail vaccine",
            administration_date=cls.vaccine_date,
            reminder_due_date=cls.vaccine_due,
            reminder_state=Vaccination.ACTIVE,
            additional_notes="QA vaccination notes",
        )
        cls.vaccine_ids.append(str(vaccine.pk))

        playwright = sync_playwright().start()
        cls.addClassCleanup(playwright.stop)
        cls.browser = playwright.chromium.launch(
            headless=True, executable_path=os.getenv("CHROMIUM_PATH")
        )
        cls.addClassCleanup(cls.browser.close)

    def new_page(self):
        context = self.browser.new_context(
            locale="en-GB", timezone_id="Europe/Istanbul"
        )
        self.addCleanup(context.close)
        page = context.new_page()
        page.set_default_timeout(15000)
        return page

    def login(self, page, role):
        page.goto(BASE_URL + "/login.html")
        page.locator("#role-" + role + "-btn").click()
        if role == "owner":
            page.locator("#owner_id").fill("OWN-000001")
        else:
            page.locator("#vet_email").fill("vet@example.com")
        page.locator("#password").fill(os.environ["TEST_PASSWORD"])
        page.locator("#login-submit-btn").click()
        page.wait_for_url("**/" + role + "-dashboard.html")
        if role == "owner":
            expect(page.locator("#pet-pills")).to_contain_text("Mia")
        else:
            expect(page.locator("#theme-toggle")).to_be_enabled()

    @staticmethod
    def api_records(page, resource="medical-records"):
        # Use the real authenticated browser flow without returning its token.
        return page.evaluate(
            """async endpoint => {
                const {apiFetch} = await import('/frontend/js/api.js');
                return await apiFetch(endpoint);
            }""",
            f"/pets/{MIA_ID}/{resource}?limit=100",
        )["items"]

    @staticmethod
    def screenshot(page, name):
        directory = os.getenv("QA_SCREENSHOTS")
        if directory:
            output = Path(directory)
            output.mkdir(parents=True, exist_ok=True)
            page.screenshot(path=str(output / (name + ".png")), full_page=True)

    def labels_from_rows(self, rows):
        expect(rows).to_have_count(3)
        labels = []
        for text in rows.all_text_contents():
            matches = [label for label in EXPECTED_LABELS if label in text]
            self.assertEqual(len(matches), 1, "A fixture row must identify one record")
            labels.append(matches[0])
        return labels

    def test_same_date_order_matches_api_in_both_portals(self):
        owner = self.new_page()
        self.login(owner, "owner")
        api_rows = [
            row for row in self.api_records(owner) if row["id"] in EXPECTED_IDS
        ]
        self.assertEqual([row["id"] for row in api_rows], EXPECTED_IDS)
        self.assertEqual(
            [row["visit_date"] for row in api_rows],
            [self.today.isoformat(), self.today.isoformat(), self.old_date.isoformat()],
        )
        owner.locator('[data-tab="tab-medical"]').click()
        owner_rows = owner.locator("#medical-records-list .record-item").filter(
            has_text=PREFIX
        )
        owner_labels = self.labels_from_rows(owner_rows)
        self.assertEqual(owner_labels, EXPECTED_LABELS)
        self.screenshot(owner, "clinical-order-owner")
        owner.reload()
        expect(owner.locator("#tab-medical")).to_be_visible()
        self.assertEqual(self.labels_from_rows(owner_rows), owner_labels)

        vet = self.new_page()
        self.login(vet, "vet")
        vet_api_rows = [
            row for row in self.api_records(vet) if row["id"] in EXPECTED_IDS
        ]
        self.assertEqual([row["id"] for row in vet_api_rows], EXPECTED_IDS)
        vet.goto(
            BASE_URL + f"/vet-clinical.html?ownerId=OWN-000001&petId={MIA_ID}"
        )
        search = vet.locator("#clinicalSearch")
        expect(search).to_be_enabled()
        search.fill(PREFIX)
        vet_rows = vet.locator("#clinicalTableBody tr")
        vet_labels = self.labels_from_rows(vet_rows)
        self.screenshot(vet, "clinical-order-vet")
        vet.reload()
        expect(search).to_be_enabled()
        search.fill(PREFIX)
        self.assertEqual(self.labels_from_rows(vet_rows), vet_labels)
        self.assertEqual(
            vet_labels,
            owner_labels,
            "Both portals must retain date-descending/API UUID-descending order; "
            "same-day record order is not creation-time order.",
        )

    def test_detail_dialogs_preserve_content_and_close_without_edits(self):
        page = self.new_page()
        self.login(page, "vet")
        before_records = self.api_records(page)
        before_vaccines = self.api_records(page, "vaccinations")
        page.goto(
            BASE_URL + f"/vet-clinical.html?ownerId=OWN-000001&petId={MIA_ID}"
        )
        search = page.locator("#clinicalSearch")
        expect(search).to_be_enabled()
        search.fill(HIGH_ID)
        row = page.locator("#clinicalTableBody tr")
        expect(row).to_have_count(1)
        row.get_by_role("button", name="View Details", exact=True).click()
        clinical = page.locator("#clinicalDetailsModal")
        expect(clinical).to_be_visible()
        for selector, value in {
            "clinicalDetailId": HIGH_ID,
            "clinicalDetailPet": "Mia",
            "clinicalDetailDate": self.today.strftime("%d.%m.%Y"),
            "clinicalDetailType": "Routine Checkup",
            "clinicalDetailDiagnosis": PREFIX + " high",
            "clinicalDetailReason": "QA clinical reason",
            "clinicalDetailFindings": "QA clinical findings",
            "clinicalDetailTreatment": "QA treatment",
            "clinicalDetailMedication": "QA medication",
            "clinicalDetailNotes": "QA clinical notes",
        }.items():
            expect(page.locator("#" + selector)).to_have_text(value)
        expect(page.locator("#clinicalDetailId")).not_to_be_visible()
        expect(page.locator("#createClinicalModal")).not_to_be_visible()
        expect(page.locator("#editClinicalModal")).not_to_be_visible()
        self.screenshot(page, "clinical-details-content")
        clinical_text = clinical.inner_text()
        page.locator("#closeClinicalDetails").click()
        expect(clinical).not_to_be_visible()
        row.get_by_role("button", name="View Details", exact=True).click()
        expect(clinical).to_be_visible()
        self.assertEqual(clinical.inner_text(), clinical_text)
        page.keyboard.press("Escape")
        expect(clinical).not_to_be_visible()

        page.goto(
            BASE_URL + f"/vet-vaccinations.html?ownerId=OWN-000001&petId={MIA_ID}"
        )
        search = page.locator("#vaccinationSearch")
        expect(search).to_be_enabled()
        search.fill(VACCINE_ID)
        row = page.locator("#vaccinationsTableBody tr")
        expect(row).to_have_count(1)
        row.get_by_role("button", name="View Details", exact=True).click()
        vaccine = page.locator("#vaccinationDetailsModal")
        expect(vaccine).to_be_visible()
        for selector, value in {
            "vaccinationDetailId": VACCINE_ID,
            "vaccinationDetailPet": "Mia",
            "vaccinationDetailName": "QA detail vaccine",
            "vaccinationDetailDate": self.vaccine_date.strftime("%d.%m.%Y"),
            "vaccinationDetailDue": self.vaccine_due.strftime("%d.%m.%Y"),
            "vaccinationDetailNotes": "QA vaccination notes",
        }.items():
            expect(page.locator("#" + selector)).to_have_text(value)
        expect(page.locator("#vaccinationDetailId")).not_to_be_visible()
        expect(page.locator("#createVaccinationModal")).not_to_be_visible()
        self.screenshot(page, "vaccination-details-content")
        vaccine_text = vaccine.inner_text()
        page.locator("#closeVaccinationDetails").click()
        expect(vaccine).not_to_be_visible()
        row.get_by_role("button", name="View Details", exact=True).click()
        expect(vaccine).to_be_visible()
        self.assertEqual(vaccine.inner_text(), vaccine_text)
        page.keyboard.press("Escape")
        expect(vaccine).not_to_be_visible()
        self.assertEqual(self.api_records(page), before_records)
        self.assertEqual(self.api_records(page, "vaccinations"), before_vaccines)
