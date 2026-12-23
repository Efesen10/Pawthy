# Pawthy — SonarQube and Technical Debt Report (Sprint 4)

**Date:** 23 December 2026
**Tool:** SonarQube Community Build 26.12 (local, Docker Compose)
**Scope:** `develop` at `7d3e9ee`, then the same code with the fixes on `fix/sonar-new-issues`

## 1. Summary

| Metric | 17 Dec (first analysis) | 23 Dec (before fixes) | 23 Dec (after fixes) |
|---|---|---|---|
| Quality gate | Passed | **Failed** | **Passed** |
| Open issues | 71 | 81 | 66 |
| New issues | – | 15 | 0 |
| Security issues | – | 0 | 0 |

- Overall coverage: 95.1% (23 Dec, before the frontend-only fixes).
- New code coverage: 92.8% (required: at least 80%).
- New code duplication: 0.1% (required: at most 3%).
- Security hotspots: 0.

The first 17 December analysis also reported 3 security findings. They were fixed the same day.

## 2. Fixed in this sprint

The 15 new-code issues that failed the quality gate were fixed:

- 8 unhandled promises in `vet.js`
- 2 `sort()` calls without a compare function in `vet.js`
- 4 form labels not associated with a control (vet pages)
- 1 empty heading in `owner-dashboard.html`

Note: the unhandled promises now log errors to the browser console. The user does not see a message for these errors.

## 3. Remaining technical debt

66 issues, all **Medium** severity and all **Reliability**. SonarQube estimate: 5 h 26 min.

| Category | Count | Where | Risk |
|---|---|---|---|
| Form labels and inputs not associated | 33 | Vet pages, owner dashboard | Harder to use with screen readers |
| Unhandled promises | 32 | `vet.js` (28), `public.js` (4) | A failed request may go unnoticed by the user |
| Duplicate CSS property (`gap`) | 1 | `owner.css` | Low: one declaration overrides the other |

The issues were not reviewed one by one, so some may turn out to be false positives.

## 4. Repayment plan (next sprint)

1. Fix the 2 inputs without a label (`owner-dashboard.html` line 98, `vet-vaccinations.html` line 49).
2. Handle the promise errors with a visible message for the user, using one shared helper.
3. Fix the remaining 31 form labels, one page per pull request.
4. Remove the duplicate CSS property.

## 5. Process and tooling gaps

- CI does not run SonarQube; the analysis is run manually.
- CI does not configure MySQL, so tests there do not run against the database used in Docker.
- CI does not run the JavaScript tests in `frontend/tests`.
- The local SonarQube uses the embedded database, which is meant for evaluation only.
- SonarQube Community Build does not scan for injection vulnerabilities such as SQL injection or XSS.
