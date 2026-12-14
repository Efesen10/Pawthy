# Pawthy — Sprint 3 Code Coverage Report

**Owner:** Sıla Gevrek  
**Role:** Quality Assurance / Test Automation  
**Version:** 0.2  
**Related Issue:** #33  
**CI Dependency:** #30

## 1. Objective

The objective is to verify the automated Django tests and achieve at least 50% code coverage for the Sprint 3 MVP requirements.

## 2. Execution Environment

| Field | Value |
|---|---|
| Execution Date | 13 December 2026 |
| Branch | develop |
| Commit SHA | b39863ec72bd1cd246b0fa4532fccbfe2b79dfac |
| Python Version | 3.12.16 |
| Coverage Version | 7.18.0 |
| Test Database | SQLite |
| CI Platform | GitHub Actions |
| CI Status | Success |

## 3. Test Execution Results

| Metric | Result |
|---|---:|
| Total Tests | 105 |
| Passed | 105 |
| Failed | 0 |
| Errors | 0 |
| Skipped | 0 |
| Execution Time | 84.391 seconds |

## 4. Code Coverage Results

| Metric | Result |
|---|---:|
| Total Measured Lines | 1380 |
| Covered Lines | 1308 |
| Uncovered Lines | 72 |
| Required Coverage | 50% |
| Actual Line Coverage | 94.78% |
| Coverage Target | Met |

## 5. Coverage Measurement

The following commands were executed through the CI pipeline:

```bash
coverage run manage.py test
coverage report --fail-under=50
coverage xml
```

The coverage configuration excludes migrations, test files,
virtual environments, settings, WSGI and ASGI files.

The reported percentage represents full Django test-suite
line coverage, including unit and API tests. Separate
unit-only coverage and branch coverage were not measured.

## 6. Test Evidence

- [GitHub Actions CI Run](https://github.com/HUARGE/Pawthy/actions/runs/49120912289)
- [Coverage Report Artifact](https://github.com/HUARGE/Pawthy/actions/runs/49120912289/artifacts/16678823612)

## 7. Verification Status

- [x] Automated test execution verified
- [x] Coverage measurement verified
- [x] Minimum 50% coverage achieved
- [x] CI evidence documented
- [ ] P0 test-case traceability completed
- [ ] Manual and integration checks completed
- [ ] Final QA verification completed

## 8. Conclusion

All 105 automated Django tests passed successfully.
The measured line coverage is 94.78%, exceeding
the required minimum of 50%.

The coverage target has been achieved. Final QA approval
remains pending until the planned P0 test cases and
remaining manual checks are verified.
