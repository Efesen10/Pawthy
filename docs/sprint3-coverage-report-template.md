# Pawthy - Sprint 3 Code Coverage Report

**Owner:** Sila Gevrek  
**Role:** Quality Assurance / Test Automation  
**Version:** 0.3  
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
