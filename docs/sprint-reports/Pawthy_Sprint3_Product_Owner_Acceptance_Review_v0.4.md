# Pawthy — Sprint 3 Product Owner MVP Acceptance Review

**Project:** Pawthy — Pet Health Portal  
**Course:** BM321 Software Engineering · Team 10  
**Document owner:** Deniz Alagöz — Product Owner / Requirements Engineer  
**Version:** 0.4 (checklist section removed)  
**Manual review date:** 13 December 2026  
**Evidence update:** 14 December 2026  
**Sprint 3 submission deadline:** 14 December 2026  
**Status:** **TEAM FEEDBACK RECEIVED — CORE MVP FLOW MANUALLY VERIFIED; FINAL QA AND RELEASE ACCEPTANCE PENDING**  
**Requirements baseline:** Final Sprint 2 SRS (US-01–US-14); *Pawthy — Sprint 3 MVP Scope & Acceptance Criteria* v0.1, Sections 1–4.  
**Repository:** https://github.com/HUARGE/Pawthy  
**Team-review note:** The Product Owner reports positive content feedback from QA, Technical Lead, and other teammates on 14 December. This is informal feedback, not a recorded formal QA/release approval.  
**MVP scope document:** [Sprint 3 MVP Scope & Acceptance Criteria](https://github.com/HUARGE/Pawthy/blob/develop/docs/Pawthy_Sprint3_MVP_Scope_and_Acceptance_Criteria_DRAFT%20(1).md)

> **Acceptance boundary:** This review records the Product Owner's observed **local, manual MVP demonstration**, not completion of every SRS acceptance criterion or independent proof of server-side security. “Core flow observed: PASS” means that the specific user-facing action was witnessed. It does **not** mean the full User Story is Done. Final release acceptance requires QA evidence, unresolved-scope review, and a successful CI result tied to the submitted revision.

## 1. Purpose and review scope

This document evaluates whether the first integrated Pawthy MVP demonstrates the seven **Sprint 3 P0 implementation slices** agreed for the initial product flow: **US-01, US-02, US-03, US-04, US-05, US-07 and US-08**. It also records observations that may inform the Sprint 4 Product Backlog, without retroactively changing the approved Sprint 3 scope.

**Review objectives:**

1. Walk through the owner/veterinarian experience from account provisioning to read-only medical history.
2. Record observed results against the existing `MVP-XX.Y` acceptance checks.
3. Distinguish **manual UI verification** from **backend authorization, unit/API testing, and full-SRS completion**.
4. Record follow-up usability and requirement-alignment items for team triage.
5. Provide a traceable Product Owner review for the Sprint 3 release package.
6. Acknowledge additional team-delivered functionality and contributor-provided test evidence without mislabeling it as an independent Product Owner test.

## 2. Review environment and evidence limits

| Item | Observed / documented value |
|---|---|
| Review date | 13 December 2026 |
| Environment | Local Windows development environment, Django development server (`http://127.0.0.1:8000/`) |
| Frontend entry points | `/frontend/index.html`, `/frontend/vet-login.html`, `/frontend/login.html` |
| Data | Synthetic local test data; no real owner or animal medical information intentionally used |
| Database | Local SQLite configuration used for the manual walkthrough |
| Accounts / fixtures | One veterinarian; Test Owner A and Test Owner B; a pet named Luna belonging to Owner A |
| Evidence | Product Owner's live manual walkthrough and screenshots shared during review; screenshot files not yet committed to the repository |
| Local source revision | **Not captured** during the walkthrough; the exact local commit SHA must be recorded before relating this test to a final release/tag |
| Automated QA | Not performed by the Product Owner in this walkthrough; see Section 6 for independently observed GitHub CI evidence |

The reviewer did **not** perform direct API requests with modified resource IDs, database/security inspection, formal invalid-field test matrices, or an exhaustive regression run. Screenshot-level verification is narrower than an automated authorization test.

## 3. P0 MVP acceptance summary

| User Story | Sprint 3 P0 slice | Manual product observation | Remaining verification / qualification |
|---|---|---|---|
| **US-01 — Create Pet Owner Accounts** | Vet provisions an owner with permanent Owner ID | **Core flow observed: PASS** | Mandatory-field negative tests, duplicate-account cases, contact-data isolation, and one-time secret behavior not fully proven |
| **US-02 — First Login & Password Management** | Temporary password and mandatory change | **Core flow observed: PASS** | Backend first-login gate, old-password invalidation, password hashing and comprehensive invalid-input checks require QA evidence |
| **US-03 — Role-Based Access Control** | Separate roles and owner-scoped data | **UI isolation observed: PASS; backend proof pending** | Direct API role/ownership-denial tests, including changed IDs, remain required |
| **US-04 — Manage Pet Profiles** | Vet creates pet; associated owner views it | **Core flow observed: PASS** | Full field-validation matrix, multi-pet scenario, owner field-write denial and other SRS criteria remain unverified |
| **US-05 — Record Health Observations** | Owner writes/reads observations; vet reads them | **Core flow observed: PASS after reauthentication** | A 401 redirect occurred earlier; API permission checks, validation edge cases and regression need QA confirmation |
| **US-07 — Manage Clinical Records** | Vet creates clinical record | **Core flow observed: PASS** | Required-field rejection, multiple same-day records and backend-only vet write permissions require QA confirmation |
| **US-08 — View Clinical Records** | Owner sees own history without edit/delete UI | **Core flow observed: PASS** | Backend write-denial, deleted-record filtering and sorting with multiple records not directly verified |

**Product Owner interpretation:** The intended minimum **user-facing** account → pet → diary → clinical record journey was demonstrated locally. This is a **provisional functional observation**, not unconditional sign-off of all P0 acceptance criteria or all seven complete SRS stories.

## 4. Detailed manual observations and acceptance traceability

### US-01 — Create Pet Owner Accounts

**Observed:** The veterinarian signed in, created Test Owner A using synthetic contact information, and saw a system-assigned Owner ID in the veterinarian interface. Test Owner B was subsequently created for an isolation check.

| MVP criterion | Product Owner observation | Status |
|---|---|---|
| MVP-01.1 — Valid owner creation and Owner ID | Owner A account created and shown in the veterinarian list with an Owner ID | **Observed: PASS** |
| MVP-01.2 — Invalid required data rejected | Missing/invalid field submissions were not independently attempted | **Not Tested** |
| MVP-01.3 — Only veterinarian can create accounts | Veterinarian creation observed; owner/anonymous POST denial not tested | **Partially Verified** |
| MVP-01.4 — Multiple pets do not duplicate owners | One pet was registered; multi-pet creation not tested | **Not Tested** |
| MVP-01.5 — Another owner cannot read contact information | Owner B did not see Owner A's pet/records; direct contact-resource isolation not tested | **Not Tested** |

### US-02 — First Login & Password Management

**Observed:** A temporary password was displayed during provisioning and noted privately by the reviewer. Owner A signed in using Owner ID and this password, was directed to the mandatory change screen, changed the password successfully, and then reached the Owner Dashboard using the new credentials. An initial password-change attempt returned a generic validation message; a compliant password subsequently worked.

| MVP criterion | Product Owner observation | Status |
|---|---|---|
| MVP-02.1 — Secure temporary password shown once | Temporary password was displayed; randomness, one-time re-display behavior and delivery restrictions not exhaustively tested | **Partially Verified** |
| MVP-02.2 — Owner ID and temporary-password authentication | Successful first-login flow observed | **Observed: PASS** |
| MVP-02.3 — Mandatory change before protected access | Change screen displayed before ordinary dashboard access; direct protected API denial not tested | **Partially Verified** |
| MVP-02.4 — Invalid inputs rejected | Generic validation error observed; specific rule, mismatch and bad-credential cases not systematically tested | **Partially Verified** |
| MVP-02.5 — Old password invalidated and hashed storage | New-password login succeeded; old-password replay and stored hash not inspected | **Partially Verified** |

### US-03 — Role-Based Access Control

**Observed:** Veterinarian and Pet Owner used separate screens. Owner A could see Luna and her clinical record. The second independent owner account did not display Luna or her clinical data in its own dashboard. The veterinarian could read owner-created health observations, with no Edit/Delete controls observed in that view. Owner A's medical record view likewise showed no Edit/Delete controls.

**Boundary:** Hiding a control or resource in the UI does **not** prove a crafted backend request would be denied.

| MVP criterion | Product Owner observation | Status |
|---|---|---|
| MVP-03.1 — Defined roles | Veterinarian and Pet Owner roles navigated successfully | **Observed: PASS** |
| MVP-03.2 — No cross-owner pet/diary/clinical access | Owner B did not see Owner A's pet or clinical records in the UI; ID tampering/API checks not done | **Partially Verified** |
| MVP-03.3 — Vet-only pet/clinical creation | Vet creation observed; unauthorized owner POST attempts not tested | **Partially Verified** |
| MVP-03.4 — Owners cannot alter official clinical records | Owner UI was read-only; backend PATCH/POST/DELETE denial not tested | **Partially Verified** |
| MVP-03.5 — Vet can read but cannot modify diary | Vet could view entries; no UI edit/delete controls; backend denial not tested | **Partially Verified** |
| MVP-03.6 — Server-side enforcement for unauthorized access | Not exercised with direct unauthorized requests during this review | **Not Tested** |

### US-04 — Manage Pet Profiles

**Observed:** The veterinarian registered Luna for Test Owner A. Luna appeared in Pet Profiles and was visible in the appropriate Owner Dashboard after refresh; Owner B did not see Luna in its own interface.

| MVP criterion | Product Owner observation | Status |
|---|---|---|
| MVP-04.1 — Vet creates owner-linked pet with Pet ID | Luna created and associated with Owner A; a technical identifier was displayed | **Observed: PASS** |
| MVP-04.2 — Required pet identity fields | Standard cat profile created; exhaustive `Other`, life-stage and required-field failures not tested | **Partially Verified** |
| MVP-04.3 — Microchip Yes/No validation | A microchip number was included in the observed pet profile; alternate status and missing-number validation were not tested | **Partially Verified** |
| MVP-04.4 — Multiple pets and owner-specific visibility | Owner-specific visibility observed, but multiple pets under one owner not tested | **Partially Verified** |
| MVP-04.5 — Estimated age and owner write restrictions | Not systematically tested | **Not Tested** |
| MVP-04.6 — Profile persists across sessions | Pet remained visible following page refresh and navigation; full persistence regression not separately run | **Partially Verified** |

### US-05 — Record Health Observations

**Observed:** Owner A used the Daily Health Log, ultimately saved observation data, and saw entries in Observation History. The veterinarian later viewed owner-created entries, including a `Normal / No Concerns` entry and a symptom-based entry. The veterinarian view had no visible Edit/Delete actions for owner entries.

**Session observation:** Earlier save attempts unexpectedly redirected the owner to login and did not create a visible observation. The local Django log showed a `401 Unauthorized` response to an observation POST. After reauthentication, saving and viewing observations succeeded. **Token expiry is plausible but not conclusively established as the root cause.** Record this as a session-feedback/reliability follow-up; rerun under controlled timing if it recurs.

| MVP criterion | Product Owner observation | Status |
|---|---|---|
| MVP-05.1 — Owner creates observation for own pet | Saved Luna observation appeared in Owner A's history | **Observed: PASS** |
| MVP-05.2 — Symptom / notes input | Symptom-based record visible; complete invalid-input rules not tested | **Partially Verified** |
| MVP-05.3 — Multiple same-day records | Multiple entries were visible; a deliberate same-day duplicate test was not documented | **Partially Verified** |
| MVP-05.4 — Timestamp defaults / future validation | Not systematically tested | **Not Tested** |
| MVP-05.5 — Normal / No Concerns logic | Normal entry observed; exclusivity with symptoms not independently tested | **Partially Verified** |
| MVP-05.6 — Owner/vet view; vet read-only | Both views observed; server-side vet write denial not tested | **Partially Verified** |
| MVP-05.7 — No health inference from empty days | No diagnostic conclusion observed; comprehensive negative check not done | **Not Tested** |

**Minor documentation follow-up:** MVP-05.2 in the original Sprint 3 scope document lists symptom or non-empty note but does not explicitly list the valid `Normal / No Concerns` alternative. That option is present in the product flow and covered by MVP-05.5; clarify the wording during the documentation cleanup without changing the underlying SRS requirement.

### US-07 — Manage Clinical Records

**Observed:** Using the veterinarian interface, the reviewer created a clinical record for Luna. The saved record appeared in the veterinarian list and was subsequently displayed in the owner view. The creation form visibly distinguished required Visit Date/Visit Type fields from optional clinical fields.

| MVP criterion | Product Owner observation | Status |
|---|---|---|
| MVP-07.1 — Vet creates a pet-linked clinical record | Successful Luna clinical-record creation | **Observed: PASS** |
| MVP-07.2 — Mandatory Visit Date and Visit Type | Inputs were marked required; backend rejection of omitted fields not tested | **Partially Verified** |
| MVP-07.3 — Routine record with optional blank fields | Routine Checkup recorded; exact optional-blank combination was not independently documented | **Partially Verified** |
| MVP-07.4 — Multiple records on one day | Not tested | **Not Tested** |
| MVP-07.5 — Persistence and authorized retrieval | Record visible in vet and owner screens | **Observed: PASS** |
| MVP-07.6 — Owner writes denied; diary separate | Screens distinguish diary and clinical records; API denial not tested | **Partially Verified** |

### US-08 — View Clinical Records

**Observed:** Owner A could open Luna's recorded Routine Checkup dated 13 December 2026 and read the clinical information in a read-only interface. No clinical Edit/Delete actions were displayed. Owner B's dashboard did not show Luna's medical records.

| MVP criterion | Product Owner observation | Status |
|---|---|---|
| MVP-08.1 — Authorized owner views own history | Luna's record visible to Owner A | **Observed: PASS** |
| MVP-08.2 — Newest-first ordering | Only the demonstrated record was inspected; chronological ordering not independently verified | **Not Tested** |
| MVP-08.3 — Populated fields, correct optional-field display | Relevant clinical fields visible; exhaustive empty-field rendering not tested | **Partially Verified** |
| MVP-08.4 — No owner edits; backend denial | No owner Edit/Delete UI; backend write-denial not tested | **Partially Verified** |
| MVP-08.5 — No cross-owner record access | Owner B did not see Owner A's record in UI; direct API access not tested | **Partially Verified** |
| MVP-08.6 — Informative empty history | No formal empty-state test recorded | **Not Tested** |

## 5. Findings and recommended Sprint 4 backlog items

The following items are **Product Owner observations and proposals**, not claims that all are accepted Sprint 4 commitments. The team should review priority and distinguish UX enhancements from SRS alignment gaps or defects affecting MVP readiness.

| Proposed ID | Observation / expected improvement | Category | Suggested treatment |
|---|---|---|---|
| **S4-UI-01** | During the 13 December walkthrough, password validation feedback was generic. [PR #57](https://github.com/HUARGE/Pawthy/pull/57), merged 14 December, reports improved password validation and field-specific messages; the Product Owner did not rerun this flow after that merge. | Usability / validation feedback | **Implemented in PR #57; PO regression verification outstanding.** Retain existing security checks |
| **S4-UI-02** | Long technical Pet/Owner/Record IDs are exposed in veterinarian tables and create awkward wrapping. Prefer owner/pet names and concise columns, with technical IDs available in details when necessary. Observation tables also need better column readability. | UI/UX | Sprint 4 candidate |
| **S4-UI-03** | Veterinarian interface unexpectedly changed from Light to Dark after saving a pet. Confirm reproducibility and preserve the selected theme across actions. | Potential UI defect | Reproduction and team triage; Sprint 4 candidate if nonblocking |
| **S4-UI-04** | Daily Health Log uses a dense form/list presentation. Improve category grouping, hierarchy, feedback after saving and overall usability. | UI/UX | Sprint 4 candidate |
| **S4-UX-05** | During the 13 December walkthrough, an observation POST returned `401`, redirected to login, and did not save; a later attempt succeeded after reauthentication. [PR #57](https://github.com/HUARGE/Pawthy/pull/57) adds session-error feedback and role-based redirection. Its description still defers unsaved-form preservation and further investigation of the `401` behavior. | Session UX / potential reliability issue | **Partly addressed in PR #57; fresh-session regression and unresolved reliability questions remain for QA/next sprint triage.** |
| **S4-ALIGN-06** | Approved owner-first navigation expects **Pet Owner → that owner's pets → selected pet records**. The Pet Owners page displayed owners but did not provide a visible route to the linked pets; the vet instead navigated through a separate global Pet Profiles screen. | Requirement alignment / workflow UX | Review against approved SRS and assess release impact before deferral; if accepted, plan owner-first navigation for Sprint 4 |

**Scope governance:** A future-sprint proposal does not waive a mandatory approved SRS requirement. In particular, owner-first navigation and any genuinely reproducible authorization/session failure must be triaged for severity, not quietly classified as cosmetic. Product Owner findings should be shared for team review before they are incorporated into the official submission.

## 6. GitHub Actions and coverage evidence (independent of manual review)

Evidence is based on GitHub and the QA author's documented report, checked **14 December 2026**. These results are separate from the Product Owner's local manual test on 13 December.

| Item | Evidence / qualification |
|---|---|
| Repository branch | `develop` |
| CI workflow | [`.github/workflows/CI.yaml`](https://github.com/HUARGE/Pawthy/blob/develop/.github/workflows/CI.yaml) |
| **Latest inspected successful CI run** | [GitHub Actions run on 14 December](https://github.com/HUARGE/Pawthy/actions/runs/49279220373) — **Success**, including the test/coverage step and an uploaded `coverage-report` artifact |
| CI commit SHA | `3f8cd9657e0b3baf5d9cb2dda26d2ee314c0b1ab` (the `develop` head inspected on 14 December) |
| **QA's measured execution** | [PR #59](https://github.com/HUARGE/Pawthy/pull/59) documents a successful [13 December CI run](https://github.com/HUARGE/Pawthy/actions/runs/49120912289) against commit `b39863ec72bd1cd246b0fa4532fccbfe2b79dfac`: **105/105 automated Django tests passed**, 1,380 statements, 72 missed, **94.78% reported line coverage** (rounded to 95%) |
| Coverage gate | CI workflow passes `coverage report --fail-under=50`; the inspected 14 December run succeeded |
| Unit-only measurement | QA's v0.2 report explicitly says the **94.78% belongs to the complete Django test suite**, including unit and API tests; **separate unit-only coverage was not measured**. Do not represent full-suite coverage as independent unit-only coverage. |
| QA document merge state | At the time of review, **PR #59 is open**, so the updated QA results exist on a PR branch but have **not yet replaced the older `develop` template**. |
| Release correlation | The Product Owner's local walkthrough SHA was not captured. The team still needs to correlate any **final `sprint-3` tag** with the submitted revision and successful CI evidence. |

**Readiness interpretation:** The latest inspected `develop` CI passed and uploaded coverage evidence. The QA report records 105 passed tests and measured full-suite coverage above the 50% gate. These facts do not, by themselves, close every outstanding acceptance criterion or resolve the unit-only measurement distinction in the assignment.

## 7. Deferred scope, release dependencies, and next actions

**P1/P2 prioritization remains as defined in the MVP Scope document:** US-09, US-10, US-11 and US-12 were P1 candidates; US-06, US-13 and US-14 were P2 candidates. The Product Owner's walkthrough focused on P0; it did **not independently verify** the P1 functions described below. Full-SRS criteria outside the P0 slices—including advanced pet-profile management, password recovery, and veterinarian clinical-record soft-delete/restore—remain open unless separately verified and accepted. **Owner Health Diary editing was also reported as fixed and manually checked in merged PR #57**, and veterinarian **clinical-record editing was implemented and developer-tested** as documented below; neither was independently regression-tested by the Product Owner after those changes.

### 7.1 Additional delivered functionality — contributor evidence, not independent PO verification

GitHub's merged [PR #54](https://github.com/HUARGE/Pawthy/pull/54), authored by **Aybüke Altınışık** on 13 December 2026, documents additional **veterinarian frontend integration** and manual checks. These contributions are recorded to recognize implemented work beyond the P0 demonstration; **no full P1 User Story is marked accepted solely on the basis of a developer's PR description**. Backend and integrated feature work involved other contributors and must not all be attributed to a single frontend contributor.

| Function / scope | Contribution and evidence | Reported testing | Product Owner status |
|---|---|---|---|
| **US-07 — Clinical-record editing** (additional to initial P0 create/view slice) | Aybüke's PR #54 integrates the veterinarian edit workflow; backend editing changes are documented in [PR #48](https://github.com/HUARGE/Pawthy/pull/48) and related integration in [PR #53](https://github.com/HUARGE/Pawthy/pull/53). | PR #54 reports **manual clinical-record edit verification**. | **Developer-reported pass; not independently tested by PO.** Editing must not be represented as absent. |
| **US-09 / US-10 — Vaccination records, catalogue, reminders** (P1) | Aybüke's PR #54 integrates veterinarian vaccination management, vaccine catalogue, reminders and prefilled vaccination forms. Vaccination backend/services/tests were added in [PR #49](https://github.com/HUARGE/Pawthy/pull/49). | PR #54 explicitly reports **manual vaccination creation**. Reminder behavior is integrated but not individually listed as manually verified in the PR. | **Implemented/reported; P1 acceptance criteria pending independent or QA verification.** |
| **US-11 — Availability / weekly working hours** (P1) | PR #54 integrates clinic contact, weekly hours, availability blocks and calendar presentation; underlying scheduling work also appears in PR #53. | PR #54 reports **availability-block creation, editing and removal** manually verified. | **Developer-reported pass for these actions; full US-11 criteria not PO-tested.** |
| **US-12 — Veterinarian-managed appointments** (P1) | PR #54 integrates appointment/calendar functions and improves availability display; backend scheduling and related tests appear in PR #53. | PR #54 reports **appointment creation, cancellation and calendar synchronization** manually verified. | **Developer-reported pass for these actions; ownership isolation and full US-12 criteria not PO-tested.** |

**Automated test context:** PR #54's author reports **105/105 backend tests passing locally with SQLite**. This is contributor-reported execution, separate from the successful GitHub Actions evidence in Section 6. The PR description states that its own CI verification was pending at submission time. Neither the reported developer checks nor the Product Owner's UI walkthrough substitutes for the QA verification checklist and server-side negative authorization tests.

**Contribution attribution:** The veterinarian frontend work is traceable to Aybüke's [PR #47](https://github.com/HUARGE/Pawthy/pull/47) and PR #54. PR #53, PR #49 and PR #48 establish that P1 backend work and clinical editing were also developed or integrated through other contributions. The team should validate the final feature ownership and acceptance status before publication.

### 7.2 Post-walkthrough changes reported on 14 December

- **[PR #57 — Owner frontend fixes](https://github.com/HUARGE/Pawthy/pull/57), merged:** Improved password-rule feedback, session handling and role-based login redirection; fixed Other-symptom custom descriptions and Daily Health Log editing/updating. The PR author reports manual testing. These changes postdate the Product Owner's local walkthrough and **have not been independently retested by the Product Owner**. PR #57 still notes unsaved form data and additional `401` investigation as follow-ups.
- **[PR #58 — Scrum Master documents](https://github.com/HUARGE/Pawthy/pull/58), merged:** Sprint 3 Scrum Master Report, Team Contributions and Submission Checklist are now available under `docs/sprint-reports/`. The Scrum Master documentation credits the Product Owner's MVP walkthrough but does not replace this acceptance matrix.
- **[PR #59 — QA coverage documentation](https://github.com/HUARGE/Pawthy/pull/59), open when checked:** QA has documented measured test and coverage results; final P0 traceability and QA approval remain pending in the authored report.

These changes should be represented as **implemented/reported** rather than automatically upgrading the untested criteria in Section 4 to Product Owner PASS.

## 8. Product Owner conclusion and sign-off

**Current decision: TEAM-REVIEWED PRODUCT OBSERVATIONS — CORE USER-FACING MVP FLOW DEMONSTRATED; FINAL RELEASE ACCEPTANCE PENDING.**

The manual walkthrough showed the central user journey from veterinarian account management to owner-specific pet/diary information and read-only clinical history. These successful observations support Sprint 3 MVP readiness, but they do **not** establish full acceptance of every SRS criterion or server-side authorization. The session-related `401` observation and the owner-first navigation gap are recorded for review, not concealed or automatically treated as accepted Sprint 4 deferrals.

The Product Owner reports that QA, the Technical Lead and other teammates expressed that the draft report content was acceptable. This **feedback supports publication of the review document**, but it is not evidence that all remaining negative authorization checks were executed or that the final release was formally accepted. The reviewer recommends finalizing the QA traceability, confirming any release-impacting issues, and ensuring the exact tagged revision is supported by successful CI evidence.

| Review role | Decision / evidence | Date |
|---|---|---|
| Product Owner / Requirements Engineer | Core manual walkthrough documented; **team content feedback reported positive; final release sign-off pending** | 14 December 2026 |
| QA / Test Automation | QA coverage report PR #59 prepared; **105 tests and 94.78% full-suite coverage documented**. P0 traceability/final QA sign-off pending. Team content feedback reported positive by PO. | 14 December 2026 |
| Technical Lead / Developers | Team content feedback reported positive by PO; **final release-impact and requirements-alignment decision not independently documented here**. | 14 December 2026 |
| Scrum Master / Release coordination | Pending final commit/tag and submission evidence | Pending |

## 9. References and change log

**Repository references**

- [Sprint 3 MVP Scope & Acceptance Criteria — current draft](https://github.com/HUARGE/Pawthy/blob/develop/docs/Pawthy_Sprint3_MVP_Scope_and_Acceptance_Criteria_DRAFT%20(1).md)
- [Sprint 3 QA Verification Checklist](https://github.com/HUARGE/Pawthy/blob/develop/docs/sprint3-verification-checklist.md)
- [Sprint 3 QA Test Plan](https://github.com/HUARGE/Pawthy/blob/develop/docs/sprint3-test-plan.md)
- [Sprint 3 Code Coverage Report — QA PR #59 (pending merge)](https://github.com/HUARGE/Pawthy/pull/59)
- [Sprint 3 Task Allocation & Implementation Plan](https://github.com/HUARGE/Pawthy/blob/develop/docs/sprint-reports/sprint3-mvp-task-allocation.md)
- [Latest inspected CI run — 14 December 2026](https://github.com/HUARGE/Pawthy/actions/runs/49279220373)
- [QA coverage measurement run — 13 December 2026](https://github.com/HUARGE/Pawthy/actions/runs/49120912289)
- [Owner frontend/session/diary fixes — PR #57 (Sudenaz)](https://github.com/HUARGE/Pawthy/pull/57)
- [Sprint 3 Scrum Master documentation — PR #58 (İclal)](https://github.com/HUARGE/Pawthy/pull/58)
- [QA coverage evidence — PR #59 (Sıla)](https://github.com/HUARGE/Pawthy/pull/59)
- [Veterinarian P0 frontend integration — PR #47 (Aybüke)](https://github.com/HUARGE/Pawthy/pull/47)
- [Veterinarian P0/P1 frontend integration and developer test notes — PR #54 (Aybüke)](https://github.com/HUARGE/Pawthy/pull/54)
- [Veterinarian clinical-edit backend — PR #48](https://github.com/HUARGE/Pawthy/pull/48)
- [P1 scheduling and integrated APIs — PR #53](https://github.com/HUARGE/Pawthy/pull/53)
- [Vaccination API and reminders — PR #49](https://github.com/HUARGE/Pawthy/pull/49)
- [Sprint 3 project Pull Requests](https://github.com/HUARGE/Pawthy/pulls)
- [Sprint 3 project Issues](https://github.com/HUARGE/Pawthy/issues)

| Version | Date | Change | Status |
|---|---|---|---|
| 0.1 | 9 December 2026 | First Product Owner manual MVP review, P0 evidence matrix, observed issues, provisional Sprint 4 proposals, CI evidence and pending release checks | **Draft — Pending Team/QA Review** |
| 0.2 | 13 December 2026 | Added Aybüke's traceable veterinarian frontend contributions, reported P1/clinical-edit tests and separate developer-vs-PO-vs-QA evidence status | Draft — Pending Team/QA Review |
| 0.3 | 13 December 2026 | Updated latest CI evidence, QA PR #59 status, merged PRs #57/#58, and informal team content feedback; clarified deferred work and acceptance boundary | Team content feedback received — final release sign-off pending |
| **0.4** | **14 December 2026** | Removed the Product Owner / team release checklist; retained the acceptance analysis, QA qualifications, evidence and sign-off status | **Team content feedback received — final release sign-off pending** |

**This document records positive informal team content feedback but does not assert final QA/release sign-off, Sprint 3 tag creation or course submission.**
