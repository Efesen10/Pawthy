"""Follow-up QA on real local pages. Run with e2e/run_final.py.

The optional QA_FOLLOWUP_EVIDENCE directory receives measurements and screenshots.
The checks document their sampled scope; they do not certify all browsers or
replace a review of the agreed Figma designs.
"""

import json
import os
import re
import time
import unittest
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from playwright.sync_api import expect, sync_playwright

BASE = "http://localhost:8001/frontend/"
MIA = "11111111-1111-4111-8111-111111111111"
SECOND = "33333333-3333-4333-8333-333333333333"


@unittest.skipUnless(
    os.getenv("APP_ENV") == "test" and os.getenv("TEST_PASSWORD"),
    "Use the disposable run_final.py environment",
)
class FinalNavigationLayout(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from pets.models import Pet

        mia = Pet.objects.get(pk=MIA)
        cls.second = Pet.objects.create(
            id=SECOND, owner=mia.owner, name="QA Luna", species_code="CAT",
            date_of_birth=mia.date_of_birth, sex="FEMALE", life_stage="YOUNG_ADULT",
            birth_date_accuracy="EXACT", microchip_status="NO",
        )
        cls.addClassCleanup(cls.second.delete)
        pw = sync_playwright().start()
        cls.addClassCleanup(pw.stop)
        cls.browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"))
        cls.addClassCleanup(cls.browser.close)

    def setUp(self):
        self.context = self.browser.new_context(
            locale="en-US", timezone_id="Europe/Istanbul",
            viewport={"width": 1440, "height": 1000},
        )
        self.addCleanup(self.context.close)
        self.p = self.context.new_page()
        self.p.set_default_timeout(15000)
        self.evidence = os.getenv("QA_FOLLOWUP_EVIDENCE")
        if self.evidence:
            Path(self.evidence).mkdir(parents=True, exist_ok=True)

    def write_evidence(self, name, data):
        if self.evidence:
            (Path(self.evidence) / name).write_text(
                json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8"
            )

    def login(self, role="vet", owner="OWN-000001"):
        p = self.p
        p.goto(BASE + "login.html")
        if role == "vet":
            p.click("#role-vet-btn")
            p.fill("#vet_email", "vet@example.com")
        else:
            p.fill("#owner_id", owner)
        p.fill("#password", os.environ["TEST_PASSWORD"])
        p.click("#login-submit-btn")
        p.wait_for_url("**/" + ("vet-dashboard.html" if role == "vet" else "owner-dashboard.html"))
        expect(p.locator("#theme-toggle")).to_be_enabled()
        p.wait_for_load_state("networkidle")

    def workspace_ready(self, pet="Mia"):
        expect(self.p.locator(".pet-overview-card h2")).to_have_text(pet)
        expect(self.p.locator("html")).not_to_have_class(re.compile("workspace-pending"))
        expect(self.p.locator("#workspacePetSwitcher")).to_be_enabled()

    def test_full_owner_pet_navigation_and_switch(self):
        p = self.p
        self.login()
        p.locator(".sidebar-nav").get_by_role("link", name="Pet Owners", exact=True).click()
        owner = p.locator("#ownersTableBody tr").filter(has_text="owner1@example.com")
        expect(owner).to_have_count(1)
        owner.get_by_role("button", name="View Owner", exact=True).click()
        expect(p.locator(".page-header")).to_contain_text("OWN-000001")
        table = p.locator("#petsTableBody")
        expect(table).to_contain_text("Mia")
        expect(table).to_contain_text("QA Luna")
        expect(table).not_to_contain_text("Rex")
        table.locator("tr").filter(has_text="Mia").get_by_role("button", name="View Pet", exact=True).click()
        self.workspace_ready()
        switch = p.locator("#workspacePetSwitcher")
        expect(switch.locator("option")).to_have_count(2)
        self.assertEqual(set(switch.locator("option").all_text_contents()), {"Mia", "QA Luna"})
        p.locator(".pet-context-navigation").get_by_role("button", name="Clinical Records", exact=True).click()
        self.workspace_ready()
        switch.select_option(SECOND)
        self.workspace_ready("QA Luna")
        self.assertTrue(urlsplit(p.url).path.endswith("vet-clinical.html"))
        self.assertEqual(parse_qs(urlsplit(p.url).query)["ownerId"], ["OWN-000001"])
        self.assertEqual(parse_qs(urlsplit(p.url).query)["petId"], [SECOND])
        expect(p.locator("#clinicalTableBody tr")).to_have_count(0)
        expect(p.locator("#clinicalMessage")).to_contain_text("No")
        p.locator(".pet-context-navigation").get_by_role("link", name="Reminders", exact=True).click()
        self.workspace_ready("QA Luna")
        expect(p.locator("#remindersTableBody tr")).to_have_count(0)
        expect(p.locator("#remindersMessage")).to_contain_text("No")
        p.locator(".pet-workspace-back").click()
        expect(p.locator("#petsTableBody")).to_contain_text("QA Luna")
        p.get_by_role("link", name="Back to Pet Owners", exact=False).click()
        other = p.locator("#ownersTableBody tr").filter(has_text="owner2@example.com")
        other.get_by_role("button", name="View Owner", exact=True).click()
        expect(p.locator(".page-header")).to_contain_text("OWN-000002")
        expect(p.locator("#petsTableBody")).to_contain_text("Rex")
        expect(p.locator("#petsTableBody")).not_to_contain_text("Mia")
        expect(p.locator("#petsTableBody")).not_to_contain_text("QA Luna")

    def test_delayed_workspace_has_no_unrelated_visible_content(self):
        self.login()
        p = self.p
        p.add_init_script("""(() => {
            window.qaWorkspaceFrames = [];
            function sample() {
                const pending = document.documentElement.classList.contains('workspace-pending');
                const children = [...document.querySelectorAll('.main-content > :not(#workspaceLoading)')];
                const visible = children.filter(el => {
                    const s = getComputedStyle(el);
                    return s.visibility !== 'hidden' && s.display !== 'none' && el.getBoundingClientRect().width > 0;
                });
                if (window.qaWorkspaceFrames.length < 3000) {
                    const loading = document.getElementById("workspaceLoading");
                    window.qaWorkspaceFrames.push({pending, visible: visible.length,
                        loading: !!loading && loading.getBoundingClientRect().width > 0 &&
                                 getComputedStyle(loading).visibility === "visible",
                        heading: document.querySelector('.page-header h1')?.textContent || ''});
                }
                requestAnimationFrame(sample);
            }
            requestAnimationFrame(sample);
        })();""")

        def delayed(route):
            response = route.fetch()
            time.sleep(0.12)
            route.fulfill(response=response)

        p.route("**/api/v1/**", delayed)
        evidence = []
        p.goto(BASE + f"vet-pets.html?ownerId=OWN-000001&petId={MIA}")
        for name in ("Overview", "Clinical Records", "Reminders", "Health Observations", "Vaccinations"):
            if name != "Overview":
                # Overview renders buttons. The other modules render links.
                role = "button" if name == "Clinical Records" else "link"
                p.locator(".pet-context-navigation").get_by_role(role, name=name, exact=True).click()
            self.workspace_ready()
            frames = p.evaluate("window.qaWorkspaceFrames")
            self.assertTrue(frames, name)
            waiting = [f for f in frames if f["pending"]]
            self.assertTrue(waiting, name)
            self.assertTrue(any(f["loading"] for f in waiting), name)
            violations = [f for f in waiting if f["visible"]]
            evidence.append({"module": name, "frames": len(frames),
                             "pending_frames": len(waiting), "loading_frames": sum(f["loading"] for f in waiting),
                             "violations": violations})
            self.assertEqual(violations, [], name)
        self.write_evidence("workspace-transition-results.json", evidence)

    def test_multi_pet_tab_refresh_and_landing_modifier_click(self):
        p = self.p
        self.login("owner")
        p.locator(".pet-pill").filter(has_text="QA Luna").click()
        for tab in ("journal", "medical", "vaccines", "appointments", "profile"):
            p.click(f'[data-tab="tab-{tab}"]')
            p.reload()
            expect(p.locator(".pet-pill.active")).to_contain_text("QA Luna")
            expect(p.locator("#tab-" + tab)).to_be_visible()
        p.wait_for_load_state("networkidle")
        p.click("#logout-btn")
        expect(p.locator("#login-submit-btn")).to_be_visible()
        self.login("owner", "OWN-000002")
        expect(p.locator("#pet-pills")).to_contain_text("Rex")
        expect(p.locator("#pet-pills")).not_to_contain_text("QA Luna")
        p.goto(BASE + "index.html")
        for target in ("login.html", "vet-login.html"):
            with self.context.expect_page() as opened:
                p.locator(f'header a[href="{target}"]').click(modifiers=["Control"])
            child = opened.value
            child.wait_for_load_state()
            self.assertTrue(urlsplit(child.url).path.endswith(target))
            child.close()

    def test_page_layout_matrix(self):
        p = self.p
        results, failures = [], []
        self.login("owner")
        for role in ("owner", "vet"):
            if role == "owner":
                pages = [(name, None) for name in ("profile", "journal", "medical", "vaccines", "appointments")]
            else:
                self.login("vet")
                query = f"?ownerId=OWN-000001&petId={MIA}"
                pages = [(name, "vet-" + name + ".html" + (query if name in (
                    "pets", "observations", "clinical", "vaccinations", "reminders") else ""))
                    for name in ("dashboard", "owners", "pets", "observations", "clinical", "vaccinations", "reminders", "availability", "appointments")]
            for name, url in pages:
                p.set_viewport_size({"width": 1440, "height": 1000})
                if url:
                    p.goto(BASE + url)
                else:
                    p.click(f'[data-tab="tab-{name}"]')
                p.wait_for_load_state("networkidle")
                expect(p.locator("#theme-toggle")).to_be_enabled()
                if url and "petId=" in url:
                    self.workspace_ready()
                for theme in ("light", "dark"):
                    if p.locator("html").get_attribute("data-theme") != theme:
                        p.click("#theme-toggle")
                    expect(p.locator("html")).to_have_attribute("data-theme", theme)
                    expect(p.locator("#theme-toggle")).to_be_enabled()
                    for width in (1440, 768, 390):
                        p.set_viewport_size({"width": width, "height": 1000})
                        p.evaluate("document.fonts.ready")
                        p.evaluate("() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)))")
                        metrics = p.evaluate("""() => ({
                            scroll_width: document.documentElement.scrollWidth,
                            viewport: innerWidth,
                            split_dates: [...document.querySelectorAll(
                                '.pet-vaccination-panel td, .pet-clinical-panel td, .pet-reminder-panel td'
                            )].filter(cell => {
                                if (!/^[0-9]{2}[.][0-9]{2}[.][0-9]{4}$/.test(cell.textContent.trim())) return false;
                                const range = document.createRange();
                                range.selectNodeContents(cell);
                                return range.getClientRects().length > 1;
                            }).length,
                            labels: [...document.querySelectorAll('h1,h2,h3')].filter(el => {
                                const s = getComputedStyle(el);
                                return s.visibility !== 'hidden' && s.display !== 'none' && el.getBoundingClientRect().width;
                            }).map(el => ({text: el.textContent.trim(), color:getComputedStyle(el).color})),
                        })""")
                        row = {"role": role, "page": name, "theme": theme, "width": width, **metrics}
                        results.append(row)
                        if metrics["scroll_width"] > width + 1 or metrics["split_dates"]:
                            failures.append(row)
                        if self.evidence:
                            p.screenshot(path=Path(self.evidence) / f"{role}-{name}-{theme}-{width}.png", full_page=True)
        self.write_evidence("page-layout-results.json", results)
        self.assertEqual(len(results), 84)
        self.assertEqual(failures, [], "Page overflow or a split vet record date")
