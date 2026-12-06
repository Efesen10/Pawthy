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
