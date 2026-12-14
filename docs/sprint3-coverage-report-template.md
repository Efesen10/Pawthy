# Pawthy - Sprint 3 Code Coverage Report

**Owner:** Sila Gevrek  
**Role:** Quality Assurance / Test Automation  
**Version:** 0.4
**Related Issue:** #33  
**CI Dependency:** #30  
**Related Pull Request:** #59

## 1. Objective

Verify the automated Django tests and achieve at least
50% code coverage for the Sprint 3 MVP requirements.

## 2. Execution Environment

| Field | Value |
|---|---|
| Execution Date | 14 December 2026 |
| Branch | feature/33-qa-execution-evidence |
| Branch Commit | f95a86efb8586998850096cca85b3f9cd0f048d0 |
| Tested Merge Commit | db0fbf5ad37b6dba7502ec5c1a4785de8f790833 |
| Python Version | 3.12.16 |
| Coverage Version | 7.18.0 |
| Test Database | SQLite |
| CI Platform | GitHub Actions |
| CI Run | 43 |
| CI Status | Success |

## 3. Test Execution Results

| Metric | Result |
|---|---:|
| Total Tests | 135 |
| Passed Tests | 135 |
| Failed Tests | 0 |
| Errors | 0 |
| Skipped Tests | 0 |
| Test Execution Time | 120.639 seconds |
| Test Job Duration | 2 minutes 18 seconds |

All automated tests completed successfully.

## 4. QA Test Contributions

The following regression test files were added
as part of Issue #33:

- `accounts/test_qa_regression.py`
- `pets/test_qa_regression.py`

| Test Category | Added Tests |
|---|---:|
| Unit Tests | 14 |
| Database and Model Tests | 2 |
| API and Authorization Tests | 14 |
| Total New Tests | 30 |

All 30 additional tests passed within the full
automated test suite.

## 5. Code Coverage Results

| Metric | Result |
|---|---:|
| Minimum Required Coverage | 50% |
| Total Statements | 1380 |
| Covered Statements | 1309 |
| Missed Statements | 71 |
| Actual Line Coverage | 94.86% |
| Rounded CI Coverage | 95% |
| Coverage Threshold | PASS |

The full automated test suite exceeds the required
coverage threshold by 44.86 percentage points.

## 6. Coverage Comparison

| Metric | Previous | Current |
|---|---:|---:|
| Total Tests | 105 | 135 |
| Passed Tests | 105 | 135 |
| Failed Tests | 0 | 0 |
| Covered Statements | 1308 | 1309 |
| Missed Statements | 72 | 71 |
| Line Coverage | 94.78% | 94.86% |

The additional regression tests improve verification
of existing functionality and authorization rules,
even where code was already covered.

## 7. Coverage Commands

```bash
coverage run manage.py test
coverage report --fail-under=50
coverage xml
```


## Final QA Execution Update - Version 0.4

### Extended Unit Test Contributions

| Module | Additional Unit Tests | Result |
|---|---:|---|
| Accounts | 22 | PASS |
| Pets | 32 | PASS |
| Vaccinations | 14 | PASS |
| Total | 68 | PASS |

New test files:

- `accounts/test_qa_unit_extended.py`
- `pets/test_qa_unit_extended.py`
- `vaccinations/test_qa_unit_extended.py`

### Unit Test Coverage Progress

| Execution Stage | Line Coverage |
|---|---:|
| Initial unit test measurement | 43.70% |
| After accounts unit tests | 46.23% |
| After pets unit tests | 48.99% |
| After vaccinations unit tests | 51.45% |

### Final Unit Test Coverage

| Metric | Result |
|---|---:|
| Required Coverage | 50% |
| Total Statements | 1380 |
| Covered Statements | 710 |
| Missed Statements | 670 |
| Unit Test Line Coverage | 51.45% |
| Coverage Threshold | PASS |

The local unit test coverage exceeds the required
threshold by 1.45 percentage points.

### Final GitHub Actions Results

| Field | Value |
|---|---|
| Execution Date | 14 December 2026 |
| Pull Request | #59 |
| Related Issue | #33 |
| Branch | feature/33-qa-execution-evidence |
| Branch Commit | 8706509 |
| CI Run | 51 |
| CI Status | Success |
| Total Tests | 203 |
| Passed Tests | 203 |
| Failed Tests | 0 |
| Errors | 0 |
| Skipped Tests | 0 |
| Test Execution Time | 83.203 seconds |
| Test Job Duration | 1 minute 37 seconds |
| Coverage Artifact | coverage.xml |

### Full Suite Coverage Comparison

| Metric | Baseline | CI #43 | CI #51 |
|---|---:|---:|---:|
| Total Tests | 105 | 135 | 203 |
| Covered Statements | 1308 | 1309 | 1313 |
| Missed Statements | 72 | 71 | 67 |
| Line Coverage | 94.78% | 94.86% | 95.14% |

### Final QA Contributions

| Test Category | Added Tests |
|---|---:|
| Unit Tests | 82 |
| Database and Model Tests | 2 |
| API and Authorization Tests | 14 |
| Total QA Tests Added | 98 |

### Final Assessment

- Minimum 50% unit test coverage: ACHIEVED.
- Local unit test coverage: 51.45%.
- Full automated test suite coverage: 95.14%.
- All 203 automated tests passed in GitHub Actions.
- All 98 additional QA tests passed.
- No automated test failures were observed.
- CI reported a non-blocking Node.js 20 deprecation warning.

Unit-only coverage was measured locally. Full suite
coverage was independently confirmed by GitHub Actions.

Manual verification, remaining P0 scenario validation
and pull request review are tracked separately.

**Automated QA Result: PASS**

**Coverage Acceptance Criterion: ACHIEVED**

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

