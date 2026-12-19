# Pawthy | Sprint 4 QA test report

**Tester** Sıla Gevrek · **Date** 17 December 2026 · **Branch** `test/sprint4-acceptance-verification`

## Latest regression result

**All 223 Django tests passed in 85.211 seconds.** Django found 223 tests, reported no system check issues and completed with OK. This local run includes the six acceptance tests and the four Sprint 4 integration tests. The earlier targeted runs overlap this suite.

The five Playwright tests passed on the earlier integration branch. They were run separately and have not been rerun on the acceptance branch. No updated line coverage or CI result is claimed for this revision.

## Earlier baseline on `test/sprint4-integration-e2e`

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

## Follow-up on develop after [PR #74](https://github.com/HUARGE/Pawthy/pull/74)

On 17 December, the targeted run on local develop (410cc8e) passed all 27 tests in 0.283 seconds. These are repeat checks. The 218 total above describes the earlier full run. The subsequent full run on the acceptance branch is reported above.

```powershell
docker compose run --rm --build web python manage.py test pets.test_qa_regression pets.test_sprint4_integration -v 2
```

The run included serializer validation, regression and API integration tests. Cross-owner observation edits and deletes returned 404. Owner attempts to change another pet's clinical diagnosis returned 403. The diagnosis, pet association and record count were preserved. INT-04 also confirmed that the vet could read observations but could not create, edit or delete them.

| Reference | Additional manual evidence | Result for this check |
| --- | --- | --- |
| TC-06 | The temporary password was absent from the account details when reopened after the password change. | Pass |
| TC-18 | Cat and Dog registrations succeeded. Other required a species name. Rabbit was accepted with breed omitted. | Pass |
| TC-19 | With microchipping enabled, registration required a number. The owner profile showed the supplied 15-digit number after registration. | Pass |
| TC-21 | Luna's owner profile showed 2024-06-15 (Estimated) and YOUNG_ADULT. | Pass |
| TC-26 | The tester changed only the date, leaving the time at 17:48. The backdated entry showed 16 December at 17:48 in the UI. The database held 16 December 14:48 UTC for observation and 17 December 14:49:18 UTC for creation. The UI matched the stored observation time in Istanbul. | Pass for separate timestamps |
| TC-27 | Saving only Normal / No Concerns with no notes created one history entry. | Pass |
| TC-29 | Luna's history was empty before the first entry. Unrecorded days were not marked healthy. Vomiting did not generate a diagnosis. | Pass |
| TC-38 | A routine checkup saved with required fields only. The read-only owner view displayed 2026-12-17 and ROUTINE_CHECKUP without broken placeholders. | Pass |

### Additional API checks on develop

The tester reported all four selected classes passed. No separate count or duration was supplied. These checks overlap prior runs and are excluded from the original total.

```powershell
docker compose run --rm --build web python manage.py test pets.tests.P0EndpointTests accounts.tests.OwnerAccountTests accounts.tests.AuthTests accounts.tests.PasswordTests -v 2
```

- **TC-08** Temporary-password sessions received HTTP 403 with PASSWORD_CHANGE_REQUIRED for pets, symptoms, observations and owner lists.
- **TC-11 to TC-16** Anonymous pet listing returned HTTP 401. An owner could not create another owner, create a pet or post a clinical record. A different owner received HTTP 404 for another pet's clinical history.
- **TC-39 and TC-40** Clinical lists excluded soft-deleted records and returned visible records newest first. This does not establish that the owner cannot delete a record through the detail endpoint.

## Acceptance verification after PR #74

**17 December 2026** · Branch `test/sprint4-acceptance-verification` · Based on `410cc8e`

The targeted Django run completed with **6 passed, 0 failures, 0 errors in 1.320 seconds**. The first launch failed during module discovery because the file was under `__pycache__`. Moving it to `pets/test_sprint4_acceptance.py` resolved the import error.

| Test | Evidence | Result |
| --- | --- | --- |
| Anonymous requests (TC-16) | All 18 selected account and pet operations returned 401. Account IDs, password hashes and pet, diary and clinical data were unchanged. | Pass |
| First login (TC-08) | The same 18 operations returned 403 with PASSWORD_CHANGE_REQUIRED. Password change invalidated the old token. Fresh login restored access to the owner's pet, diary and clinical history. | Pass |
| Clinical isolation (TC-40) | The second owner retrieved their own record. The other history returned 404. Both attempted edits returned 403 and preserved data. | Pass |
| Owner writes (TC-13, TC-14, TC-39) | Both owners were denied pet creation, pet edits and clinical writes. The test accepted 403 or 405 for clinical DELETE because the detail view implements PATCH only. Stored data remained unchanged. | Pass |
| Temporary password (TC-06) | The password matched the stored hash, was absent from subsequent list and detail responses and produced no Django test email. | Pass |
| Vet creation (TC-13) | The vet created a dog and a linked clinical record. Both requests returned 201 and the database relationships matched. | Pass |

Reproduce the targeted run from the project root.

```powershell
docker compose run --rm --build web python manage.py test pets.test_sprint4_acceptance -v 2
```

### Scope and remaining checks

The six tests cover the selected operations. They do not establish full permission coverage across all application routes. The password generator uses Python's secrets.choice. The email assertion checks Django's test outbox only. SMS delivery was not independently tested. No application defect was confirmed in this run.

Independent review of the follow-up is pending.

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
