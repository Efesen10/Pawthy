# Pawthy — Sprint 3 QA Test Plan

**Owner:** Sıla Gevrek — Quality Assurance / Test Automation  
**Version:** 0.1 | **Status:** Proposed / Pending team review  
**Target:** 14 December 2026

## 1. Objective and scope

Verify the seven P0 MVP slices (US-01, US-02, US-03, US-04, US-05, US-07, US-08) using automated Django unit tests, API tests and manual integrated checks. Demonstrate genuine automated unit-test code coverage of at least 50%, plus a successful GitHub Actions run for the submitted revision. P1/P2 and deferred full-story criteria remain outside the initial test scope unless explicitly approved.

## 2. Baseline and dependencies

- Sprint 3 MVP Scope and Acceptance Criteria, v0.1 (proposed).
- Sprint 3 MVP Task Allocation and Implementation Plan, 2 December 2026 (proposed).
- Django REST backend and MySQL architecture; actual apps, routes, payloads, authentication and test database setup must be confirmed against implementation.
- PR #29 / issue #30: CI pipeline and coverage configuration owned by DevOps. The PR description states that CI is expected to fail before the Django skeleton is available.
- As observed on 6 December, the develop root does not show a backend or manage.py. Test execution and coverage are not yet verified. Confirm whether implementation exists in other branches with developers.

## 3. Test levels

| Level | Target | Approach |
|---|---|---|
| Unit | Model/domain validation, password logic, permissions and ordering | Django test runner; isolate business rules where practical |
| API | Authentication, object ownership, input validation, persistence and forbidden operations | Django REST Framework API tests if confirmed by the implementation; real test database and synthetic data |
| Integration/manual | Role-specific screens, one-time password display, empty states and end-to-end flow | Verify against working frontend/backend; capture evidence |
| Regression | Existing verified P0 behaviour | Rerun relevant tests after code changes |

API tests must use the agreed route and payload contract; do not invent routes or substitute mock-only tests for actual authorization checks. For denied operations, verify response, absence of protected data, and absence of unintended database changes. Confirm exact status codes with developers (e.g., 401/403 for unauthenticated requests depending on authentication; 403/404 for forbidden object access as applicable).

## 4. Synthetic fixtures

| Fixture | Purpose |
|---|---|
| Veterinarian | Authorized account creation, pet registration and clinical record creation |
| Owner A | Temporary-password flow, own pet and diary, read-only clinical history |
| Owner B | Cross-owner negative authorization checks |
| Pet A1 and A2 | Multiple pets belonging to Owner A |
| Pet B1 | Separate ownership, list and detail isolation |
| Diary entries and clinical records | Valid/invalid inputs, same-day records, ordering, empty states |

Use synthetic names, contact details and credentials only. Generate temporary passwords using production logic; never commit real secrets. Create authenticated and unauthenticated clients and a first-login-pending owner. Reset test data between tests.

## 5. Coverage and execution

Once the backend and CI configuration are available:
1. Confirm the working directory, installed dependencies, database settings and test discovery with backend/DevOps owners.
2. Run the Django suite; capture test count, failures and errors.
3. Run the agreed coverage command over the application source (not merely the tests themselves).
4. Review missing lines and add meaningful tests, prioritizing uncovered security and business-rule branches.
5. Rerun until the agreed automated unit-test measurement reaches at least 50%; retain raw output and CI evidence.

Illustrative commands only, to be aligned with PR #29 and the actual project layout:

```sh
python manage.py test
coverage erase
coverage run manage.py test
coverage report -m --fail-under=50
```

The final measurement must identify the tool/version, source scope, exclusions, whether branch coverage is enabled, statement/branch counts as applicable, test selection, commit SHA and CI run/artifact link. If unit and API tests run together, disclose this and agree with the team how the unit-test requirement is demonstrated; report a separate unit-only measurement if needed. PR #29 proposes excluding migrations, tests and settings; confirm the actual configuration. Do not change exclusions to inflate coverage.

## 6. Entry and exit criteria

**Entry:** Runnable backend, agreed API/permission behaviour, isolated test database and test runner. Planning and fixture design can begin earlier.

**Exit:** All P0 MVP checks verified or explicitly reported as unresolved; successful CI run; actual automated unit-test coverage >=50% over agreed scope; defects documented; evidence tied to the submitted commit; deferred full SRS criteria remain in backlog.

## 7. Defect reporting and evidence

Open a GitHub issue for a reproduced defect, including title, MVP ID, revision, environment, synthetic reproduction steps, expected vs actual result, severity and evidence. Do not file unimplemented agreed backlog scope as a verified defect. Track blockers separately.

Use `sprint3-verification-checklist.md` for acceptance traceability. Final coverage report: not yet measured. Current execution status: Not Run / backend dependency pending. No passing tests or coverage values are claimed.

## 8. Git workflow

Confirm existing QA issue and assigned branch with the Scrum Master. Follow CONTRIBUTING.md and the proposed `feature/<issue-no>-short-description` convention; target develop and obtain at least one independent reviewer approval. Do not close the full QA issue until the actual implementation and evidence are complete.
