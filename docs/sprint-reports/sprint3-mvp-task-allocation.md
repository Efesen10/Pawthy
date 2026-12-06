# Pawthy — Sprint 3 P0 MVP Task Allocation and Implementation Plan

**Date:** 2 December 2026  
**Submission deadline:** 14 December 2026  
**Prepared by:** Efe Şen — Lead Software Architect & Technical Lead  
**Status:** **TEAM-REVIEWED — TASK ALLOCATION ACCEPTED (2 December 2026).** The team accepted the planning proposal as reported by the Technical Lead. This does not establish a final sprint commitment, completed implementation, successful tests, or formal Product Owner approval of unresolved scope decisions.

## 1. Verified baseline

- Deniz's `Pawthy_Sprint3_MVP_Scope_and_Acceptance_Criteria_DRAFT (1).md` was merged into `develop` through **PR #28** on 2 December. Its content remains Proposed / Pending Review.
- The `develop` branch does not yet contain a Django project (`manage.py`, `requirements.txt`). A runnable backend and test suite have not yet been verified.
- Hüseyin's **PR #29**, from `feature/ci-pipeline`, is **Draft/Open** as of 2 December. The workflow and coverage configuration have been prepared, but they cannot be treated as evidence of successful tests or at least 50% coverage before the Django project is available and the pipeline is successfully executed.
- The Sprint 2 architecture selects **a Django REST backend, MySQL, and HTML/CSS/JavaScript**. The older `docs/devops/ci-cd-plan.md` still leaves FastAPI versus Django undecided. The published `api/openapi.yaml` v0.6.3 is not fully aligned with the new SRS concerning Owner ID login, mandatory phone numbers, pet identity information, and the clinical record lifecycle. API changes require a shared technical decision and review by the responsible API contributor.
- An **OpenAPI `0.7.0-srs-draft.1` proposal** was prepared on 22 November 2026. It is **not the official API contract** and must be compared with the current branch and reviewed by Deniz and the API owner. The architect can provide the proposal for team review.
- The complete canonical version of the final SRS PDF was not directly reviewed during this assessment. This plan is based on the supplied Sprint 3 MVP draft and the Sprint 2 architecture and alignment documents available in GitHub.

## 2. P0 scope — aligned with the Product Owner's proposal

**Initial demonstration objective:** The veterinarian signs in, creates a Pet Owner account and receives its temporary password. The owner signs in using their Owner ID and changes the temporary password before accessing protected functionality. The veterinarian registers a pet; the owner records a health observation for that pet; the veterinarian views the observation without modifying it and creates a clinical record. The owner views their own medical history without edit/delete permissions. A second owner is denied access to those private records by the backend. The team demonstrates a successful CI run and genuine automated unit-test coverage of at least 50%.

| Order | User story / work package | Implementation dependencies | Proposed backend owner | Proposed frontend owner | QA verification |
|---|---|---|---|---|---|
| 0 | Project foundation, database, API contract | Django/MySQL, authentication decision, folder structure | Hüseyin (setup), Efe (architecture/API review) | Aybüke + Sudenaz (UI foundation) | Sıla (test setup) |
| 1 | **US-01 — Create Pet Owner Accounts** | Backend foundation, Owner ID generation | Hüseyin | Aybüke (vet interface) | Sıla |
| 2 | **US-02 — First Login & Password Management** | US-01, secure password hashing | Hüseyin | Sudenaz (owner login) | Sıla |
| 3 | **US-03 — Role-Based Access Control** | US-01/02; cross-cutting across all endpoints | **Efe** (backend permissions/ownership), Hüseyin (authentication integration) | Aybüke + Sudenaz (role-based UI routing) | Sıla (negative API tests) |
| 4 | **US-04 — Manage Pet Profiles** | US-01/03, pet model | **Efe** | Aybüke (vet registration), Sudenaz (owner view) | Sıla |
| 5 | **US-05 — Record Health Observations** | US-03/04, owner-pet relationship | **Efe** | Sudenaz (owner diary), Aybüke (vet read-only view) | Sıla |
| 6 | **US-07 — Manage Clinical Records** | US-03/04, clinical record model | Hüseyin (with Efe's API/model review) | Aybüke (vet interface) | Sıla |
| 7 | **US-08 — View Clinical Records** | US-07 and US-03, owner isolation | **Efe** | Sudenaz (owner medical history) | Sıla |

**Workload warning:** Both Efe and Hüseyin must allocate time to active backend development. If Efe only prepares architecture documents and Hüseyin only handles CI, backend capacity will be insufficient for the seven P0 stories. Sıla should develop tests in parallel with implementation, while Aybüke and Sudenaz develop the frontend. The team has accepted this allocation for planning; implementation estimates and individual capacity must still be validated.

### Team-wide responsibilities

- **Efe — Lead Software Architect / Technical Lead:** Finalize API endpoints, payloads, and data relationships with the development team; coordinate Django/MySQL architecture decisions; implement the US-03/04/05/08 backend slices; document API–SRS discrepancies; review technical PRs; coordinate frontend/backend integration and maintain the technical integrity of the demonstration.
- **Hüseyin — DevOps / Full-stack Engineer:** Establish the Django project foundation, `manage.py`, `requirements.txt`, database configuration, migrations, and authentication infrastructure; implement the US-01/02/07 backend slices; maintain `.github/workflows/CI.yaml` and `.coveragerc`; produce evidence of a successful CI run, coverage of at least 50%, and the coverage artifact; complete PR #29 once the project foundation and tests are available.
- **Aybüke — Frontend / Veterinarian Interface:** Implement veterinarian login, owner account creation, pet registration, read-only owner diary access, and clinical record creation screens; connect them to the real backend and handle invalid form inputs and forbidden operations.
- **Sudenaz — Frontend / Pet Owner Interface:** Implement Owner ID login, mandatory first password change, the owner's pet list, observation creation, read-only clinical history, and appropriate empty and unauthorized-access states.
- **Sıla — Quality Assurance / Test Automation:** Prepare the test plan, Django unit/API tests, synthetic fixtures (one veterinarian and two distinct owners), cross-owner authorization tests, coverage report, bug issues, and verification checklist. Backend developers share responsibility for maintaining relevant tests.
- **Deniz — Product Owner / Requirements Engineer:** Review and approve the P0 implementation slices and their acceptance criteria; manage scope and backlog; confirm the conditions for deferring P1/P2; validate the demonstration; resolve product behavior questions arising from SRS/OpenAPI discrepancies. Do not mark a partially implemented user story fully Done.
- **İclal — Scrum Master:** Break the work into issues, coordinate owners, dependencies, and due dates; monitor daily blockers and PR reviews; coordinate the requirement for at least one independent approval; maintain the sprint report and accurate meeting records.

## 3. Proposed implementation schedule

This schedule is provisional and must be adjusted to confirmed team capacity.

| Dates | Target / expected delivery evidence | Responsible members and dependencies |
|---|---|---|
| **2–3 December** | P0 review; record the Django/MySQL and plain JavaScript decisions; agree on frontend/backend directories, API routes/payloads, issue and branch plan; prepare the backend foundation PR | Deniz, Efe, Hüseyin; İclal coordinates |
| **4–5 December** | Initial working backend and login UI for US-01/02/03; owner A/B test accounts; test runner operating in CI | Hüseyin, Efe, Sıla |
| **6–8 December** | US-04 pet profiles and US-05 diary; persistent database records; veterinarian and owner interfaces; negative RBAC tests | Efe, Aybüke, Sudenaz, Sıla |
| **9–10 December** | US-07 clinical record creation and US-08 owner read-only history; actual API integration | Hüseyin, Efe, Aybüke, Sudenaz |
| **11–12 December** | Complete veterinarian/owner demo flow; second-owner access denial checks (403/404 as applicable); bug fixes; successful CI run; genuine coverage of at least 50% | Sıla, Hüseyin, Efe; entire team supports integration |
| **13 December** | Demo rehearsal; documentation, backlog and PR evidence; release preparation; avoid adding new non-P0 scope | Deniz, İclal, Efe |
| **14 December** | Final evidence and release/tag in accordance with the instructor's submission requirements | İclal, Hüseyin, Deniz, subject to team approval |

**Team review checkpoints:** 6 December (interim review of foundation, authentication and initial integration) and 12 December (final internal review of the MVP and available CI/coverage evidence), as proposed in the team chat. These are separate from the 14 December submission deadline.

**P1 rule:** Consider US-09 (Manage Vaccination Records), US-11 (Manage Clinic Availability), US-12 (Manage Scheduled Appointments), and US-10 (View Vaccination Reminders) only when the P0 demonstration and tests are stable and capacity remains. P2 comprises US-06, US-13, and US-14. Do not begin P1 while P0 completion is at risk. **Scope clarification required:** the team chat describes P1 as required additions after P0, whereas the written MVP proposal makes P1 conditional on P0 stability and remaining time. The Product Owner should confirm the final sprint commitment; the full SRS requirements remain in the backlog.

## 4. Key acceptance checks

1. Only the veterinarian can create Pet Owner accounts or clinical records; unauthorized backend requests are rejected.
2. The Owner ID is unique, stable, and independent of the phone number. A phone number is mandatory.
3. The temporary password is displayed only once and must be replaced before the owner can use other protected functions. Passwords are securely hashed.
4. A different owner cannot view another owner's pet, diary, or clinical data by altering URLs or resource IDs.
5. Pet registration validates species, sex, life stage, Exact/Estimated birth date, and the conditional microchip number requirement.
6. A diary entry contains at least one symptom or a non-empty note. Future observation timestamps are rejected, and Normal / No Concerns cannot be combined with symptom selections.
7. Visit Date and Visit Type are mandatory for clinical records; diagnosis and medication are optional. Owners have read-only access.
8. Owner medical history is displayed newest-first; absent optional values are not misrepresented, and an informative no-record state is available.
9. Records persist in the database across logout and login. The MVP is not a UI-only mock-up.
10. There is evidence of an **observed successful GitHub Actions run** and **at least 50% automated unit-test code coverage**, with a clearly identified measurement scope.
11. Deferred SRS criteria remain visible in the Product Backlog, including US-02 password recovery/reset, US-04 photo/archive/edit workflows, US-05 owner edit/delete, and US-07 veterinarian edit/soft-delete/restore. Completing only an MVP slice does **not** justify marking the full user story Done.

## 5. Open technical decisions — target resolution: 2–3 December

- **Backend:** Use Django in accordance with the latest documented SRS and C4 architecture. Resolve the older FastAPI/Django discrepancy in the CI/CD plan through an Architecture Decision Record (ADR) or documentation update.
- **Frontend:** The documented SRS specifies HTML/CSS/JavaScript, while the team's earlier frontend plans mention React. If React is proposed, first confirm requirements compatibility and obtain Product Owner and architecture approval.
- **OpenAPI:** Jointly review the architect’s `0.7.0-srs-draft.1` proposal from 22 November. It is not the official contract. The v0.6.3 email-based `LoginRequest` and mandatory owner email conflict with the SRS requirements for Owner ID login and full name plus phone. Agree on a revision/diff plan with the responsible API contributor before frontend and backend implement different schemas.
- **Database and authentication:** Design secure password hashing, the mandatory password-change gate, role-based permissions, and object-level ownership checks from the outset. Use synthetic test data, not real passwords or medical/contact information.
- **CI and branch protection:** Complete PR #29 with verified run results after the backend foundation is available. Enable any required status check only after its name and actual execution have been verified and the team has authorized the change. `CONTRIBUTING.md` requires at least one independent reviewer approval.
- **SRS baseline:** Deniz should confirm the canonical final SRS and the previously identified missing/duplicated FR-08 section issue. The Sprint 3 MVP checks do not replace the full SRS acceptance criteria.

## 6. GitHub workflow and proposed issue breakdown

**Existing work:** PR [#28](https://github.com/HUARGE/Pawthy/pull/28) is merged; PR [#29](https://github.com/HUARGE/Pawthy/pull/29) is Draft/Open; CI Issue [#30](https://github.com/HUARGE/Pawthy/issues/30) is open.

Use `feature/<issue-no>-short-description` for new feature branches after the corresponding issue numbers are assigned. Target `develop` with PRs, keep one PR per issue, link the issue using `Closes #<issue-no>`, assign the sprint milestone and matching type/priority/area labels, and obtain at least one independent approval. Follow the merge strategy in `CONTRIBUTING.md`. İclal can coordinate issue creation and assignment. Publication of this plan is tracked by [Issue #31](https://github.com/HUARGE/Pawthy/issues/31). The implementation work packages below are proposed and are not represented as existing issues.

**Proposed issue titles/work packages:**

- `backend-foundation`
- `owner-accounts`
- `first-login-password`
- `rbac-ownership`
- `pet-profiles`
- `owner-health-diary`
- `clinical-records-write`
- `clinical-records-owner-view`
- `vet-frontend`
- `owner-frontend`
- `qa-unit-tests-coverage`
- `integration-demo-evidence`

Do not create a duplicate CI issue for work already tracked in #30.

## 7. Daily progress format

Each task owner provides a short **Done / Next / Blocker / PR link** update. İclal maintains visibility on a single sprint board. Deniz handles scope decisions, Efe handles architecture/API blockers, and Sıla reports test blockers to the relevant team members on the same day. If there is no evidence of actual integration by 6–7 December, the team should reassess capacity and the P0 implementation slices.

## References

- [Sprint 3 MVP Scope and Acceptance Criteria — Draft](https://github.com/HUARGE/Pawthy/blob/develop/docs/Pawthy_Sprint3_MVP_Scope_and_Acceptance_Criteria_DRAFT%20(1).md)
- [C4 Architecture](https://github.com/HUARGE/Pawthy/blob/develop/docs/architecture/c4-architecture.md)
- [Architecture / SRS / OpenAPI Alignment](https://github.com/HUARGE/Pawthy/blob/develop/docs/architecture/api-srs-alignment.md)
- [CI/CD Plan](https://github.com/HUARGE/Pawthy/blob/develop/docs/devops/ci-cd-plan.md)
- [Contribution Rules](https://github.com/HUARGE/Pawthy/blob/develop/CONTRIBUTING.md)
- [Team Responsibility Baseline](https://github.com/HUARGE/Pawthy/blob/develop/CONTRIBUTIONS.md)
