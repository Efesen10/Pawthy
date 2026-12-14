# Pawthy - Sprint 3 QA Verification Checklist

**Owner:** Sıla Gevrek  
**Version:** 0.3  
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
- [x] Unit-only coverage measured separately and exceeds 50% (51.45%).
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

Full-suite coverage includes unit, database and API tests.
Unit-only line coverage was measured separately in the
local environment and reached 51.45%.

Branch coverage has not been measured separately.

Deferred full-SRS requirements must be tracked
separately from Sprint 3 MVP verification.


## 7. Final Automated Verification Update - Version 0.3

**Execution Date:** 14 December 2026  
**Related Issue:** #33  
**Related Pull Request:** #59  
**Tested Branch Commit:** 8706509  
**CI Run:** 51

### Final Automated Test Results

| Verification Item | Result | Status |
|---|---:|---|
| Total automated tests | 203/203 | PASS |
| Additional QA tests | 98/98 | PASS |
| Additional unit tests | 82 | PASS |
| Database and model tests added | 2 | PASS |
| API and authorization tests added | 14 | PASS |
| Failed tests | 0 | PASS |
| Test errors | 0 | PASS |
| Skipped tests | 0 | PASS |
| Local unit-only line coverage | 51.45% | PASS |
| Full-suite line coverage | 95.14% | PASS |
| Minimum coverage requirement | 50% | ACHIEVED |
| GitHub Actions CI #51 | Success | PASS |

### Extended Unit Test Verification

- [x] Accounts extended unit tests: 22 passed.
- [x] Pets extended unit tests: 32 passed.
- [x] Vaccinations extended unit tests: 14 passed.
- [x] All 68 extended unit tests passed.
- [x] Full automated regression suite passed.
- [x] Unit-only coverage exceeds the minimum threshold.
- [x] Full-suite coverage confirmed by GitHub Actions.
- [x] Coverage report updated to version 0.4.
- [x] Non-blocking CI warning documented.

### Remaining Verification Activities

- [ ] Complete remaining P0 acceptance assertions.
- [ ] Complete manual UI verification.
- [ ] Complete fresh-session verification.
- [ ] Update detailed test case traceability.
- [ ] Complete final defect and blocker review.
- [ ] Obtain independent pull request review.

### Final Assessment

The automated testing and minimum code coverage
objectives have been achieved.

No automated test failures were observed.
GitHub Actions reported a non-blocking Node.js 20
deprecation warning.

Successful automated execution does not imply that
all manual MVP acceptance criteria have passed.

**Automated Verification: PASS**

**Coverage Acceptance Criterion: ACHIEVED**

**Final QA Approval: PENDING**

## Final Cross-Owner Regression Verification - 14 December 2026

This update supersedes the previous automated execution totals.

| Metric | Final Result |
|---|---:|
| Total automated tests | 206 |
| Passed tests | 206 |
| Additional QA tests | 101 |
| Additional unit tests | 82 |
| Additional database/model tests | 2 |
| Additional API/authorization tests | 17 |
| Previous unit-only line coverage | 51.45% |
| Final full-suite line coverage | 95.14% |
| Covered statements | 1313/1380 |
| Missed statements | 67 |
| CI run | 56 - Success |

### Additional Cross-Owner Tests

File: `pets/test_qa_regression.py`

| Test | Result |
|---|---|
| test_cross_owner_observation_mutations | PASS |
| test_cross_owner_clinical_mutations | PASS |
| test_populated_histories_are_owner_isolated | PASS |

Verified bidirectional owner isolation, unauthorized
record mutation rejection, populated history isolation,
and preservation of protected database records.

Relevant P0 cases: TC12, TC14, TC23, TC39 and TC40.

The automated cross-owner regression checks passed.
Unsupported detail GET operations were not tested.

### Execution Evidence

- Tested code commit: `b6cb17c`
- Local execution: 206 tests, OK, 213.347 seconds.
- CI execution: 206 tests, 94.984 seconds, Success.
- CI: https://github.com/HUARGE/Pawthy/actions/runs/49315400266
- Coverage artifact: `coverage.xml`

### Final Assessment

- Automated regression testing: PASS.
- Minimum coverage requirement: ACHIEVED.
- Automated cross-owner isolation checks: PASS.
- No software defects reproduced in this execution.
- Outstanding manual and P0 verification: PENDING.
- Independent PR review: PENDING.
- Final QA approval: PENDING.

