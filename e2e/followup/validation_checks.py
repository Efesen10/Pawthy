"""Browser validation follow-up for #82.

Run through e2e/run_final.py against its disposable local database. These
checks use a tr-TR browser context. QA_WINDOWS_EDGE=1 requires Microsoft Edge on Windows.
Temporary owner fixtures are independent of the runner's QA_TEMP account.
"""

import os
import secrets
import unittest
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright


BASE_URL = "http://localhost:8001/frontend"


def _create_validation_owner():
    from django.db import connections

    from accounts.services import create_owner

    try:
        owner, password = create_owner(
            full_name="QA Validation " + secrets.token_hex(4),
            phone_number="555" + str(secrets.randbelow(10**7)).zfill(7),
            email="qa-validation-" + secrets.token_hex(8) + "@example.test",
        )
        return owner.pk, owner.owner_id, password
    finally:
        connections.close_all()


def _delete_validation_owners(owner_pks):
    from django.db import connections

    from accounts.models import User

    try:
        User.objects.filter(pk__in=owner_pks).delete()
    finally:
        connections.close_all()


@unittest.skipUnless(
    os.getenv("APP_ENV") == "test" and os.getenv("TEST_PASSWORD"),
    "Requires the disposable server provided by e2e/run_final.py.",
)
class FinalValidation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        playwright = sync_playwright().start()
        cls.addClassCleanup(playwright.stop)
        cls.windows_edge = os.getenv("QA_WINDOWS_EDGE") == "1"
        if cls.windows_edge:
            if os.name != "nt":
                raise RuntimeError("The Edge check requires a Windows host.")
            cls.browser = playwright.chromium.launch(channel="msedge", headless=True)
            print(f"Microsoft Edge {cls.browser.version} on Windows, tr-TR")
        else:
            cls.browser = playwright.chromium.launch(
                headless=True, executable_path=os.getenv("CHROMIUM_PATH")
            )
        cls.addClassCleanup(cls.browser.close)

    def setUp(self):
        self.owner_pks = []
        self.addCleanup(self._cleanup_owners)
        self.context = self.browser.new_context(
            locale="tr-TR", timezone_id="Europe/Istanbul"
        )
        self.addCleanup(self.context.close)
        self.page = self.context.new_page()
        self.page.set_default_timeout(15000)
        self.assertEqual(self.page.evaluate("navigator.language"), "tr-TR")
        if self.windows_edge:
            self.assertIn("Edg/", self.page.evaluate("navigator.userAgent"))
        self.requests = []
        self.page.on(
            "request",
            lambda request: self.requests.append(
                (request.method, urlsplit(request.url).path)
            ),
        )

    def _cleanup_owners(self):
        if self.owner_pks:
            # Keep Django ORM work outside Playwright's event-loop thread.
            with ThreadPoolExecutor(max_workers=1) as executor:
                executor.submit(_delete_validation_owners, self.owner_pks).result()

    def _fresh_password_form(self):
        with ThreadPoolExecutor(max_workers=1) as executor:
            owner_pk, owner_id, temporary = executor.submit(
                _create_validation_owner
            ).result()
        self.owner_pks.append(owner_pk)
        page = self.page
        page.goto(BASE_URL + "/login.html")
        page.fill("#owner_id", owner_id)
        page.fill("#password", temporary)
        with page.expect_response("**/auth/login") as response:
            page.click("#login-submit-btn")
        self.assertEqual(response.value.status, 200)
        expect(page.locator("#change-password-section")).to_be_visible()
        return temporary

    def _assert_only_feedback(self, field, message):
        expect(self.page.locator("#" + field + "-feedback")).to_have_text(message)
        nonempty = self.page.locator(".field-feedback").evaluate_all(
            "nodes => nodes.map(node => node.textContent.trim()).filter(Boolean)"
        )
        self.assertEqual(nonempty, [message])

    def _assert_no_post(self, path):
        self.assertNotIn(("POST", path), self.requests)

    def _check_toggle(self, field, peers, standalone=False):
        page = self.page
        values = page.evaluate(
            "ids => Object.fromEntries(ids.map(id => "
            "[id, document.getElementById(id).value]))",
            peers,
        )
        toggle = page.locator('button[aria-controls="' + field + '"]')
        expect(toggle).to_have_count(1)
        for shown in (True, False):
            toggle.click()
            expect(page.locator("#" + field)).to_have_attribute(
                "type", "text" if shown else "password"
            )
            expect(toggle).to_have_text(
                ("Hide password" if shown else "Show password")
                if standalone
                else ("Hide" if shown else "Show")
            )
            for peer in peers:
                if peer != field:
                    expect(page.locator("#" + peer)).to_have_attribute(
                        "type", "password"
                    )
            # Report only a boolean on failure, never the synthetic passwords.
            preserved = page.evaluate(
                "previous => Object.entries(previous).every(([id, value]) => "
                "document.getElementById(id).value === value)",
                values,
            )
            self.assertTrue(preserved, "A visibility toggle changed a field value.")

    def test_unified_login_english_validation_in_turkish_locale(self):
        page = self.page
        page.goto(BASE_URL + "/login.html")
        self.assertTrue(page.locator("#login-form").evaluate("form => form.noValidate"))

        page.click("#login-submit-btn")
        self._assert_only_feedback("owner_id", "Enter your Owner ID.")
        page.fill("#owner_id", "OWN-000001")
        page.click("#login-submit-btn")
        self._assert_only_feedback("password", "Enter your password.")

        page.click("#role-vet-btn")
        page.click("#login-submit-btn")
        self._assert_only_feedback("vet_email", "Enter your email address.")
        page.fill("#vet_email", "invalid-email")
        page.click("#login-submit-btn")
        self._assert_only_feedback("vet_email", "Enter a valid email address.")
        page.fill("#vet_email", "vet@example.com")
        page.click("#login-submit-btn")
        self._assert_only_feedback("password", "Enter your password.")
        self._assert_no_post("/api/v1/auth/login")

    def test_standalone_vet_english_native_validation_in_turkish_locale(self):
        page = self.page
        page.goto(BASE_URL + "/vet-login.html")
        expect(page.locator("#loginButton")).to_be_enabled()
        page.click("#loginButton")
        expect(page.locator("#email")).to_have_js_property(
            "validationMessage", "Please enter your email address."
        )
        page.fill("#email", "invalid-email")
        page.fill("#password", "Synthetic-Validation-Value!9")
        page.click("#loginButton")
        expect(page.locator("#email")).to_have_js_property(
            "validationMessage", "Please enter a valid email address."
        )
        page.fill("#email", "vet@example.com")
        page.fill("#password", "")
        page.click("#loginButton")
        expect(page.locator("#password")).to_have_js_property(
            "validationMessage", "Please enter your password."
        )
        self._assert_no_post("/api/v1/auth/login")

    def test_five_password_toggles_are_independent_and_preserve_values(self):
        page = self.page
        page.goto(BASE_URL + "/login.html")
        page.fill("#password", secrets.token_urlsafe(12))
        self._check_toggle("password", ["password"])
        page.click("#role-vet-btn")
        self._check_toggle("password", ["password"])

        self._fresh_password_form()
        page.fill("#new_password", secrets.token_urlsafe(12))
        page.fill("#new_password_confirmation", secrets.token_urlsafe(12))
        fields = ["current_password", "new_password", "new_password_confirmation"]
        for field in fields:
            with self.subTest(field=field):
                self._check_toggle(field, fields)

        page.goto(BASE_URL + "/vet-login.html")
        page.fill("#password", secrets.token_urlsafe(12))
        self._check_toggle("password", ["password"], standalone=True)
        self._assert_no_post("/api/v1/auth/change-password")

    def test_password_change_english_field_feedback_in_turkish_locale(self):
        temporary = self._fresh_password_form()
        page = self.page
        form = page.locator("#change-password-form")
        self.assertTrue(form.evaluate("node => node.noValidate"))
        submit = form.locator('button[type="submit"]')
        replacement = secrets.token_urlsafe(16) + "!Aa9"
        page.fill("#current_password", "")
        page.fill("#new_password", replacement)
        page.fill("#new_password_confirmation", replacement)
        submit.click()
        self._assert_only_feedback("current_password", "Enter your current password.")

        page.fill("#current_password", temporary)
        for value, message in (
            ("short", "Password must be at least 8 characters."),
            ("123456789", "Password cannot consist entirely of numbers."),
            (temporary, "The new password must differ from the current password."),
        ):
            page.fill("#new_password", value)
            page.fill("#new_password_confirmation", value)
            submit.click()
            self._assert_only_feedback("new_password", message)

        page.fill("#new_password", replacement)
        page.fill("#new_password_confirmation", replacement + "different")
        submit.click()
        self._assert_only_feedback(
            "new_password_confirmation", "New passwords do not match."
        )
        self._assert_no_post("/api/v1/auth/change-password")

    def test_create_owner_invalid_email_and_modal_reopen_reset(self):
        page = self.page
        page.goto(BASE_URL + "/login.html")
        page.click("#role-vet-btn")
        page.fill("#vet_email", "vet@example.com")
        page.fill("#password", os.environ["TEST_PASSWORD"])
        with page.expect_response("**/auth/login") as response:
            page.click("#login-submit-btn")
        self.assertEqual(response.value.status, 200)
        page.wait_for_url("**/vet-dashboard.html")
        page.locator('.sidebar-nav a[href="vet-owners.html"]').click()
        page.wait_for_url("**/vet-owners.html")

        create = page.locator("#createOwnerButton")
        expect(create).to_be_enabled()
        create.click()
        modal = page.locator("#createOwnerModal")
        expect(modal).to_be_visible()
        self.assertTrue(page.locator("#createOwnerForm").evaluate("form => form.noValidate"))
        page.fill("#ownerFullName", "QA Validation Form")
        page.fill("#ownerPhone", "5550000098")
        page.fill("#ownerEmail", "invalid-email")
        page.click("#saveOwnerButton")
        expect(page.locator("#createOwnerError")).to_have_text(
            "Enter a valid email address."
        )
        expect(page.locator("#ownerEmail")).to_be_focused()
        self._assert_no_post("/api/v1/pet-owners")

        page.click("#cancelOwnerButton")
        expect(modal).not_to_be_visible()
        create.click()
        expect(modal).to_be_visible()
        expect(page.locator("#createOwnerError")).to_have_text("")
        for field in ("ownerFullName", "ownerPhone", "ownerEmail"):
            expect(page.locator("#" + field)).to_have_value("")
            self.assertFalse(
                page.locator("#" + field).evaluate("node => node.validity.customError"),
                "Reopened owner form retained a custom validation error.",
            )
        page.click("#saveOwnerButton")
        expect(page.locator("#createOwnerError")).to_have_text("Full name is required.")
        self._assert_no_post("/api/v1/pet-owners")


if __name__ == "__main__":
    unittest.main(verbosity=2)
