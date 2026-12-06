# Pawthy — Sprint 3 Code Coverage Report

**Owner:** Sıla Gevrek — Quality Assurance / Test Automation  
**Version:** 0.1 | **Status:** Template / Not Measured  
**Related issue:** #33 | **CI dependency:** #30 / PR #29

## 1. Acceptance target

At least 50% genuine automated unit-test code coverage over an agreed application source scope, plus a successful GitHub Actions run on the submitted revision. Acceptance-criteria coverage, API-only/manual testing and a fabricated percentage do not substitute for this requirement.

## 2. Execution metadata (complete after real run)

| Field | Value |
|---|---|
| Execution date / timezone | Pending |
| Tested branch and full commit SHA | Pending |
| Python / Django / coverage.py versions | Pending |
| Working directory and test database configuration (no secrets) | Pending |
| Unit-test selection and count | Pending |
| API/integration-test selection and count | Pending |
| Coverage source and exclusions | Pending confirmation |
| Statement or branch measurement mode | Pending confirmation |
| GitHub Actions run URL and result | Pending |
| Coverage artifact link and filename | Pending |

## 3. Planned CI measurement

PR #29's proposed workflow (inspected 6 December 2026) configures Python 3.12, installs requirements.txt and coverage, runs the following from the repository root, and uploads coverage.xml as coverage-report:

```sh
coverage run manage.py test
coverage report --fail-under=50
coverage xml
```

Proposed .coveragerc: source = .; excludes migrations, tests, virtual environments, manage.py, settings.py, wsgi.py and asgi.py, with configured excluded report lines. No explicit branch-coverage setting was observed. Confirm these settings against the final merged workflow and actual application layout; do not alter exclusions to inflate coverage. The workflow currently runs the whole Django test suite, which may include API/integration tests. Report suite composition and agree a unit-only measurement if needed to demonstrate the stated unit-test requirement. If the coverage gate fails, the current command order may stop before XML generation; coordinate any fix with the CI owner, rather than editing their workflow independently.

Suggested local diagnostic commands, only once dependencies and test environment are confirmed:

```sh
coverage erase
coverage run manage.py test
coverage report -m --fail-under=50
coverage xml
```

Capture the actual output and exit status. If the threshold is missed, inspect missing lines, add meaningful tests, rerun, and report the final real result. Do not run against production data.

## 4. Execution results

| Metric | Observed value |
|---|---|
| Tests discovered / executed | Not Run |
| Passed / failed / errors / skipped | Not Run |
| Measured executable statements | Not Measured |
| Missed statements | Not Measured |
| Covered / total branches (if enabled) | Not Measured |
| Unit-only coverage (if separately measured) | Not Measured |
| Full-suite coverage | Not Measured |
| Agreed gate result (>=50%) | Pending |
| CI run result | Not Verified |

### Per-module coverage (replace placeholder with actual tool output)

| Actual module path | Statements | Missed | Coverage | Missing lines / action |
|---|---:|---:|---:|---|
| Pending | — | — | — | Await backend and execution |

### Improvement log

| Revision | Uncovered behavior / defect | Added test or corrective action | Before / after measured coverage |
|---|---|---|---|
| Pending | — | — | — |

## 5. Evidence and sign-off

- [ ] Identify exact source denominator, exclusions, tool version and measurement mode.
- [ ] Record automated test execution and distinguish unit tests from API/integration tests.
- [ ] Verify at least 50% coverage for the agreed requirement and retain raw output.
- [ ] Link successful CI run and coverage artifact for the submitted revision.
- [ ] Record unresolved defects/blockers and update the verification checklist.
- [ ] Obtain independent PR review; record submission SHA/tag.

**Current conclusion:** No coverage result or successful test execution is claimed. This template is prepared before backend availability and is not the final Sprint 3 coverage evidence.
