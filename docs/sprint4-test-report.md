# Pawthy | Sprint 4 QA test report

**Tester** Sıla Gevrek · **Run date** 17 December 2026 · **Branch** `test/sprint4-integration-e2e`

All 218 automated tests passed locally. The run covered 213 Django tests and 5 separate Chromium tests. The nine new tests include four API integration tests and five browser tests. Final acceptance remains open for the checks listed below.

## Execution summary

| Suite | Passed | Failed | Duration |
| --- | ---: | ---: | ---: |
| Django, including 209 existing and 4 new tests | 213 | 0 | 82.380 s |
| Playwright with Chromium | 5 | 0 | 16.298 s |
| Total | 218 | 0 | 98.678 s |

The total duration sums the two reported test times. The standalone run of the four integration tests also passed and is counted only once. Manual checks are excluded. No new coverage measurement or CI result was collected for this report.

## New automated tests

### Django API integration

`pets/test_sprint4_integration.py` uses Django REST Framework's authenticated test client. Browser login is exercised separately.

| ID | Verified behavior | Result |
| --- | --- | --- |
| INT-01 | A vet creates a clinical record. The database stores the correct pet, vet and diagnosis. The owner retrieves the same record ID. | Pass |
| INT-02 | A second owner receives HTTP 404 for both populated clinical and observation lists belonging to the first owner's pet. | Pass |
| INT-03 | An owner creates and lists an observation, updates its note and deletes it. The list is empty afterward. | Pass |
| INT-04 | A vet can read observations. Create, edit and delete requests return HTTP 403. The original note and record count remain unchanged. | Pass |

### Playwright browser tests

IDs follow the method numbers in `e2e/test_sprint4_e2e.py`.

| ID | Verified behavior | Result |
| --- | --- | --- |
| E2E-01 | Owner 1 sees Mia and cannot see Rex in the pet selector. | Pass |
| E2E-02 | Owner 2 sees Rex and cannot see Mia in the pet selector. | Pass |
| E2E-03 | Vet login opens the veterinarian dashboard. | Pass |
| E2E-04 | An owner creates, edits and deletes a uniquely identified journal entry in the browser. | Pass |
| E2E-05 | Signing out returns the owner to the login form. | Pass |

## Manual acceptance evidence

References follow the [Sprint 3 verification checklist](sprint3-verification-checklist.md). Each row reports the observed behavior within the tested scope.

| Reference | Observed behavior |
| --- | --- |
| TC-06, TC-07 | Creating a test owner displayed an owner ID and temporary password. The temporary password initiated first login. |
| TC-08, TC-10 | Opening the owner dashboard directly before changing the password returned the user to the change form. After the change, the temporary password failed and the new password opened the owner portal. |
| TC-11, TC-16 | Both roles were redirected to login when opening the other role's dashboard. Invalid owner credentials and signed-out access to the owner dashboard were rejected. |
| TC-12, TC-40, TC-41 | Rex's owner saw an empty medical history after the vet created a record for Mia. Mia's record was absent from Rex's list. |
| TC-19, TC-22 | After a fresh login, Mia retained her profile details, active status and microchip value of No. |
| TC-27 | Selecting Normal / No Concerns prevented the user from selecting Vomiting. |
| TC-30, TC-34, TC-36, TC-38, TC-39 | A vet created Mia's record dated 17 December. After signing in again, her owner saw the diagnosis, treatment, medication and notes with no edit or delete controls. |
| NFR-05 | The vet saw Mia's two remaining observations with view-only controls. INT-04 separately verified API enforcement. |
| Daily health log | Creating an entry increased the count from two to three. Editing changed the symptoms and note without adding a record. Deleting restored the original count. The tester confirmed that Swelling was selected intentionally. |
| Theme | Dark mode worked in the owner portal and remained active on the vet dashboard. |

## Remaining acceptance work

- **TC-06 and TC-08** Confirm that the temporary password cannot be displayed again and review its delivery process. Check protected resources beyond the owner dashboard during first login.
- **TC-11–TC-16 and TC-39–TC-40** Reconcile earlier API evidence with the full permissions matrix. Verify remaining supported detail operations and confirm denied writes leave clinical data unchanged.
- **TC-18, TC-19 and TC-21** Check remaining species combinations, a positive microchip example and estimated age display.
- **TC-26, TC-27 and TC-29** Compare observation and creation timestamps, save a normal-only daily entry and verify the empty-day display contains no automatic diagnosis.
- **TC-38** Check the owner view of a record with optional fields omitted.

No new defect was confirmed during this run. The outstanding checks require separate evidence before final QA approval.

## Reproducing the automated runs

Run from the repository root with Docker Desktop running and the Python virtual environment active. The local run used Windows PowerShell, Python 3.12, MySQL 8.4 and Playwright 1.66.0.

1. Run the Django suite against its temporary test database.

```powershell
docker compose up -d db
docker compose run --rm --build web python manage.py test
```

2. Prepare the isolated browser environment. Starting the test web service resets and seeds its disposable test database. Save any manual evidence before restarting it. Wait for both test services to report healthy.

```powershell
python -m pip install playwright==1.66.0
python -m playwright install chromium
docker compose -f docker-compose.test.yml up -d --build
docker compose -f docker-compose.test.yml ps
```

3. Run the browser suite against the seeded application at `http://localhost:8001/frontend/login.html`. A graphical desktop is required for the current headed configuration.

```powershell
python e2e/test_sprint4_e2e.py
```
