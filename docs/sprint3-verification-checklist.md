# Pawthy - Sprint 3 QA Verification Checklist

**Owner:** Sıla Gevrek  
**Version:** 0.2  
**Status:** Automated Verification Completed / Final QA Pending  
**Related Issue:** #33  
**Related Pull Request:** #59

**Basis:** Sprint 3 MVP Scope and Acceptance Criteria,
Sprint 3 Task Allocation and Implementation Plan.

## 1. Verification Evidence

- Execution date: 14 December 2026
- CI run: 43
- Tested branch commit: f95a86efb8586998850096cca85b3f9cd0f048d0
- Total automated tests: 135
- Additional QA regression tests: 30
- Failed tests: 0
- Line coverage: 94.86%
- Minimum coverage requirement: 50%

[CI Execution Evidence](https://github.com/HUARGE/Pawthy/actions/runs/49292984348)

## 2. Status Definitions

- Pass: Acceptance criterion verified.
- Partial: Some assertions verified; further checks required.
- Fail: Executed verification failed.
- Not Run: No verified execution.
- Blocked: Verification prevented by a dependency.

## 3. MVP Verification Checklist

| MVP ID | Verification | Result | Evidence / Remaining Work |
|---|---|---|---|
| MVP-01.1 | Owner creation, unique ID and persistence | Pass | TC-01; owner persistence regression tests |
| MVP-01.2 | Required fields and invalid information rejected | Pass | TC-02; required field validation |
| MVP-01.3 | Unauthorized owner creation denied | Pass | TC-03; database side-effect checks |
| MVP-01.4 | Multiple pets linked to unchanged Owner ID | Pass | TC-04; multiple-pet regression test |
| MVP-01.5 | Foreign owner contact information protected | Pass | TC-05; foreign contact access test |
| MVP-02.1 | Secure temporary password and one-time disclosure | Partial | TC-06; manual disclosure and delivery checks pending |
| MVP-02.2 | Temporary password authentication | Pass | TC-07; first-login test |
| MVP-02.3 | First-login password-change enforcement | Partial | TC-08; complete protected-resource verification pending |
| MVP-02.4 | Invalid credentials and password changes rejected | Pass | TC-09; pending-state regression test |
| MVP-02.5 | Old password invalidated and secure hash stored | Pass | TC-10; password storage regression test |
| MVP-03.1 | Veterinarian and owner role permissions | Partial | TC-11; complete permission matrix pending |
| MVP-03.2 | Cross-owner resource isolation | Partial | TC-12; bidirectional API isolation verified; remaining detail checks pending |
| MVP-03.3 | Veterinarian-only pet and clinical creation | Partial | TC-13; complete denied-write side-effect checks pending |
| MVP-03.4 | Owner clinical writes denied | Partial | TC-14; delete and unchanged-record checks pending |
| MVP-03.5 | Veterinarian diary read-only access | Pass | TC-15; denied modification and persistence checks |
| MVP-03.6 | Anonymous and unauthorized requests denied | Partial | TC-16; complete endpoint matrix pending |
| MVP-04.1 | Registered owner and unique Pet IDs | Pass | TC-17; pet creation and persistence tests |
| MVP-04.2 | Required identity fields and species validation | Partial | TC-18; remaining species combinations pending |
| MVP-04.3 | Microchip validation and display | Partial | TC-19; serializer tests passed; UI pending |
| MVP-04.4 | Multiple pets and owner isolation | Pass | TC-20; pet ownership regression tests |
| MVP-04.5 | Estimated age and protected identity fields | Partial | TC-21; denied edit verified; UI pending |
| MVP-04.6 | Pet persistence after fresh login | Partial | TC-22; complete session verification pending |
| MVP-05.1 | Own-pet diary creation and creator association | Pass | TC-23; ownership and persistence tests |
| MVP-05.2 | Symptom and note validation | Pass | TC-24; serializer regression tests |
| MVP-05.3 | Separate same-day observations | Pass | TC-25; persistence regression test |
| MVP-05.4 | Observation timestamps | Partial | TC-26; separate creation timestamp check pending |
| MVP-05.5 | Normal / No Concerns validation | Partial | TC-27; manual daily-entry verification pending |
| MVP-05.6 | Authorized diary reads and vet write denial | Pass | TC-28; observation authorization tests |
| MVP-05.7 | Empty-day display and no automated diagnosis | Not Run | TC-29; manual UI verification pending |
| MVP-07.1 | Authorized clinical record creation | Partial | TC-30; remaining denied-request side-effect checks pending |
| MVP-07.2 | Required and optional clinical fields | Pass | TC-31; serializer regression tests |
| MVP-07.3 | Minimal routine clinical record | Pass | TC-32; clinical persistence regression test |
| MVP-07.4 | Distinct same-day clinical records | Pass | TC-33; existing automated test |
| MVP-07.5 | Clinical record persistence across sessions | Partial | TC-34; fresh-session verification pending |
| MVP-07.6 | Clinical and diary data separation | Pass | TC-35; separation regression test |
| MVP-08.1 | Own non-deleted clinical history | Partial | TC-36; manual UI verification pending |
| MVP-08.2 | Newest-first clinical history | Pass | TC-37; ordering test |
| MVP-08.3 | Populated and optional clinical fields | Partial | TC-38; UI verification pending |
| MVP-08.4 | Owner read-only clinical history | Partial | TC-39; remaining delete and UI checks pending |
| MVP-08.5 | Foreign clinical history denied | Partial | TC-40; remaining record-detail checks pending |
| MVP-08.6 | Empty clinical history | Partial | TC-41; API response verified; UI pending |

## 4. Release Evidence Checklist

- [x] Automated unit tests executed and results recorded.
- [x] Additional QA regression tests implemented.
- [x] Synthetic test fixtures implemented.
- [x] Automated API and authorization tests executed.
- [x] Cross-owner API isolation regression tests executed.
- [x] Full-suite line coverage exceeds 50%.
- [x] Successful CI execution and coverage evidence recorded.
- [x] Coverage report updated.
- [ ] Remaining acceptance assertions verified.
- [ ] Manual UI and fresh-session checks completed.
- [ ] Unit-only coverage measured separately, if required.
- [ ] Final defect and blocker review completed.
- [ ] Independent PR review and final submission recorded.

## 5. Current Evidence

| Item | Status |
|---|---|
| Backend and test runner | Verified |
| Automated test execution | PASS - 135/135 |
| Additional QA tests | PASS - 30/30 |
| Full-suite line coverage | PASS - 94.86% |
| CI run 43 | Success |
| Manual verification | Pending |
| Independent PR review | Pending |
| Final QA approval | Pending |

## 6. Limitations

Successful automated execution does not establish that
all MVP acceptance criteria have passed.

The measured coverage includes unit, database and API
tests. Unit-only and branch coverage have not been
measured separately.

Deferred full-SRS requirements must be tracked
separately from Sprint 3 MVP verification.
