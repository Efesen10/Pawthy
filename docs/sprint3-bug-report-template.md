# Pawthy — Sprint 3 QA Bug Report Template

**Owner:** Sıla Gevrek — Quality Assurance / Test Automation  
**Status:** Template only — no defect asserted  
**Related QA issue:** #33

Use one GitHub issue per reproduced defect; do not report an agreed deferred feature or pending implementation as an observed bug. Track development dependencies separately. Remove secrets and real contact/medical data from all evidence.

## Issue title

`fix: [short description of reproduced behavior]`

## Description

- **MVP ID / test case:** [e.g., MVP-03.2 / TC-12 if applicable]
- **Affected component:** [actual endpoint, module or UI]
- **Tested branch / commit SHA:** [actual revision]
- **Environment:** [test environment and relevant versions]
- **Severity:** [proposed Critical / High / Medium / Low; agree with team]
- **Reproducibility:** [actual attempts and outcomes]

## Preconditions

[Required synthetic accounts, roles, pet/record IDs and authentication state. Never include credentials or personal data.]

## Steps to reproduce

1. [Actual setup/action]
2. [Actual request or interaction]
3. [Observed result]

## Expected behavior

[Expected behavior grounded in the approved requirement/contract.]

## Actual behavior

[Observed response, error, data exposure or mutation; include actual status and relevant sanitized output.]

## Evidence

[Automated test identifier, sanitized logs/screenshots, CI run link and/or relevant code reference.]

## Retest

- [ ] Fix revision identified.
- [ ] Original reproduction rerun.
- [ ] Relevant regression/authorization tests rerun.
- [ ] Verification checklist updated with real evidence.

### Severity guidance (proposed)

- Critical: reproducible unauthorized disclosure or modification of private records, or severe authentication bypass.
- High: core P0 workflow cannot complete or a required business/security rule is broken.
- Medium: meaningful functional problem with a workaround.
- Low: minor presentation or usability issue without significant functional impact.

Adjust priority/severity with the team. A test not yet runnable is a blocker, not evidence of a defect.


---

## Sprint 3 QA Defect and Verification Report

**Owner:** Sıla Gevrek  
**Version:** 0.3  
**Execution Date:** 14 December 2026  
**Related Issue:** #33  
**Related Pull Request:** #59  
**Status:** Automated Testing Completed / Final QA Pending

### 1. Execution Evidence

- Branch: feature/33-qa-execution-evidence
- Tested branch commit: f95a86efb8586998850096cca85b3f9cd0f048d0
- CI run: 43
- CI status: Success

[GitHub Actions Execution Evidence](https://github.com/HUARGE/Pawthy/actions/runs/49292984348)

### 2. Automated Test Results

| Metric | Result |
|---|---:|
| Total Automated Tests | 135 |
| Passed Tests | 135 |
| Failed Tests | 0 |
| Test Errors | 0 |
| Skipped Tests | 0 |
| Additional QA Regression Tests | 30 |
| Full-Suite Line Coverage | 94.86% |
| Minimum Coverage Requirement | 50% |

### 3. Confirmed Defects

No defects were reproduced through failing tests
during the recorded automated CI execution.

No new defect issue is raised based solely on
this successful automated execution.

This does not establish that the application
is defect-free.

### 4. Pending Verification Register

The following items represent verification gaps,
not confirmed software defects.

| ID | Verification Gap | Related Cases | Status |
|---|---|---|---|
| QA-GAP-01 | Temporary password disclosure and delivery behavior | TC-06 | Pending |
| QA-GAP-02 | Complete authentication and role permission matrix | TC-08, TC-11, TC-16 | Pending |
| QA-GAP-03 | Remaining authorization and denied-write assertions | TC-12, TC-13, TC-14, TC-30, TC-40 | Pending |
| QA-GAP-04 | Remaining pet identity and species validation | TC-18 | Pending |
| QA-GAP-05 | Microchip and estimated age UI display | TC-19, TC-21 | Pending |
| QA-GAP-06 | Persistence across fresh login sessions | TC-22, TC-34 | Pending |
| QA-GAP-07 | Observation timestamps and daily-entry behavior | TC-26, TC-27 | Pending |
| QA-GAP-08 | Empty-day display and absence of automated diagnosis | TC-29 | Not Run |
| QA-GAP-09 | Clinical history display and read-only UI | TC-36, TC-38, TC-39, TC-41 | Pending |
| QA-GAP-10 | Separate unit-only coverage measurement | Issue #33 | Resolved - 51.45% |
| QA-GAP-11 | Independent pull request review | PR #59 | Pending |

### 5. Defect Reporting Procedure

If a defect is reproduced during remaining
verification:

1. Record the affected acceptance criterion.
2. Document reproducible steps and actual behavior.
3. Capture sanitized execution evidence.
4. Assign proposed severity.
5. Create a separate GitHub defect issue.
6. Link the defect to Issue #33.
7. Retest after the fix is implemented.

Pending verification and agreed deferred features
must not be reported as confirmed defects without
reproduction evidence.

### 6. Related QA Documentation

- `sprint3-test-plan.md`
- `sprint3-verification-checklist.md`
- `sprint3-synthetic-test-data.md`
- `sprint3-detailed-test-cases.md`
- `sprint3-coverage-report-template.md`

### 7. Final QA Assessment

- Automated test execution: PASS
- Additional QA regression tests: PASS
- Full-suite coverage threshold: PASS
- Defects reproduced in recorded CI execution: None
- Remaining acceptance verification: PENDING
- Independent review: PENDING
- Final QA approval: PENDING

The automated test suite exceeds the required
coverage threshold. Final QA approval remains
pending until outstanding verification items
are resolved.


## 8. Final Automated Defect Review - Version 0.3

**Execution Date:** 14 December 2026  
**Branch:** feature/33-qa-execution-evidence  
**Tested Branch Commit:** 8706509  
**CI Run:** 51  
**Related Issue:** #33  
**Related Pull Request:** #59

### 8.1 Final Execution Results

| Metric | Result |
|---|---:|
| Total Automated Tests | 203 |
| Passed Tests | 203 |
| Failed Tests | 0 |
| Test Errors | 0 |
| Skipped Tests | 0 |
| Additional QA Tests | 98 |
| Additional QA Unit Tests | 82 |
| Local Unit-Only Line Coverage | 51.45% |
| Full-Suite Line Coverage | 95.14% |
| Minimum Coverage Requirement | 50% |
| CI Status | Success |

### 8.2 Confirmed Defect Register

| Severity | Defects Reproduced in Automated Execution |
|---|---:|
| Critical | 0 |
| High | 0 |
| Medium | 0 |
| Low | 0 |
| Total | 0 |

No software defects were reproduced through failing
tests during the recorded automated execution.

No new software defect issue is justified solely
by these successful test results.

This finding is limited to the executed automated
tests and does not establish that the application
is defect-free.

### 8.3 Technical Warning Register

| ID | Observation | Impact | Status |
|---|---|---|---|
| QA-WARN-01 | GitHub Actions Node.js 20 deprecation warning | Non-blocking CI maintenance warning | Open - Team follow-up recommended |

The warning did not prevent successful test execution
or coverage measurement.

It is classified as a CI maintenance concern rather
than a confirmed application defect.

### 8.4 Resolved Verification Gap

| ID | Verification Gap | Evidence | Status |
|---|---|---|---|
| QA-GAP-10 | Separate unit-only coverage measurement | 710 of 1380 statements covered; 51.45% line coverage | Resolved |

The minimum unit-only coverage requirement has been
exceeded by 1.45 percentage points.

### 8.5 Remaining Verification Register

| ID | Verification Gap | Status |
|---|---|---|
| QA-GAP-01 | Temporary password disclosure and delivery behavior | Pending |
| QA-GAP-02 | Complete authentication and role permission matrix | Pending |
| QA-GAP-03 | Remaining authorization and denied-write assertions | Pending |
| QA-GAP-04 | Remaining pet identity and species acceptance assertions | Pending |
| QA-GAP-05 | Microchip and estimated age UI display | Pending |
| QA-GAP-06 | Persistence across fresh login sessions | Pending |
| QA-GAP-07 | Observation timestamps and daily-entry behavior | Pending |
| QA-GAP-08 | Empty-day display and absence of automated diagnosis | Not Run |
| QA-GAP-09 | Clinical history display and read-only UI | Pending |
| QA-GAP-11 | Independent pull request review | Pending |

Remaining verification gaps must not be classified
as confirmed defects without reproduction evidence.

### 8.6 Final Automated QA Assessment

- Automated test execution: PASS
- Additional QA tests: PASS
- Unit-only coverage threshold: PASS
- Full-suite coverage threshold: PASS
- Confirmed defects reproduced in automated execution: 0
- Automated defect review: COMPLETED
- CI maintenance warning: NON-BLOCKING
- Remaining acceptance verification: PENDING
- Independent pull request review: PENDING
- Final QA approval: PENDING

All 203 automated tests passed, including the 98
additional QA tests.

The automated testing and minimum coverage objectives
of Issue #33 have been achieved.

Final QA approval remains pending until outstanding
acceptance verification and independent review
are completed.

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

