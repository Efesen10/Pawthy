# Sprint 4 follow-up verification

27 December 2026 · [PR #95](https://github.com/HUARGE/Pawthy/pull/95) · [Acceptance review #82](https://github.com/HUARGE/Pawthy/issues/82)

## Local results

The test candidate applies the changes in this update to `ad1ff770d3955b76fec0b66083f66aa41511dd59`.
The application and test files were checked against the PR tree before the edits.
Tests used Python 3.12.16, Django 6.1.4, Playwright 1.62.0, Chromium 158.0.8127.0
on Linux, local SQLite and generated credentials. The server bound to the loopback
interface. No shared accounts or demo database were used.

| Suite | Passed | Failed |
|---|---:|---:|
| New Chromium checks | 11 | 0 |
| Previous Chromium suite, repeated | 20 | 0 |
| Django with SQLite | 245 | 0 |
| JavaScript calendar tests | 4 | 0 |
| Total | 280 | 0 |

The six supplementary walkthroughs below are outside the 280-test total.
The MySQL result in the 26 December report is historical.

## GitHub Actions on PR #95

Both checks passed for PR head [`fba586f`](https://github.com/HUARGE/Pawthy/commit/fba586fcbf20d39b6436f1eed614b77a6af07de4).

| Check | Result |
|---|---|
| [Windows Edge validation #1](https://github.com/HUARGE/Pawthy/actions/runs/52011402327/job/160814432695) | 5/5 passed on Microsoft Edge 159.0.4402.55 on Windows with browser locale `tr-TR`. |
| [CI #119](https://github.com/HUARGE/Pawthy/actions/runs/52011402155/job/160814431929) | 245/245 Django tests passed. Python statement coverage was 96%. |

These runs repeat a subset of the 280 tests above. The Edge workflow checks
the installed browser and its locale. It does not require a Turkish Windows display
language. A SonarQube decision and post-merge verification remain separate.

## Findings and retest

The first run passed 8 of 11 checks. Two browser locators assumed the owner ID
appeared in the list and that the overview used links. The tests now use the
visible account email, verify the destination ID and click the appropriate
button or link. The third check reproduced opposite same-date ordering in
the two portals. The vet view now uses the API tie-break, descending UUID.
A UUID does not convey creation time.

After correcting the locators, the delayed-response test exposed a missing
loading state in Clinical Records. Clinical Records, Health Observations and
Vaccinations now use the existing pet loading and retry UI. We also corrected
an undefined variable in the unscoped observation list, kept narrow-table dates
together and adjusted selected-pet and action button contrast. The corrected
candidate passed all 11 checks.

| Reference | Result and evidence |
|---|---|
| FUP-01 · Windows Edge | Passed. The five tests covered the unified login, standalone vet login, password change, password visibility controls and owner creation in the Windows run above. |
| FUP-02 · Login and password | Passed. Blank fields, invalid email and invalid replacement passwords produced English feedback under tr-TR. Invalid client-side values did not submit a request. |
| FUP-03 · Password controls | Passed. Show and hide preserved the input values and left peer fields masked. |
| FUP-04 · Owner form | Passed for invalid email, focus, reset and reopen. Additional success feedback was checked separately below. |
| FUP-05 · Vet navigation | Passed. Two pets of one owner could be switched without exposing another owner's pet. The selected clinical module and empty states were preserved. |
| FUP-06 · Transitions | Passed. Five modules showed loading feedback under delayed API responses. No unrelated content appeared in 322 sampled pending frames. |
| FUP-07 · Record ordering | Passed. Both portals matched the API after reload for equal dates and an older visit. |
| FUP-08 · Details | Passed. Labels, dates, hidden IDs, close, reopen, Escape and unchanged API data were verified. |
| FUP-09 · Refresh and isolation | Passed. All five tabs retained the second pet after refresh. Switching accounts isolated the owner data. Ctrl-click opened the expected separate tab for both portal links. |
| FUP-10 · Layout | Passed for the sampled criteria. The [84 measurements](sprint4-followup-layout.csv) cover 14 pages at 390, 768 and 1440 px in light and dark themes. Document widths matched viewport widths. No split dates were observed in the checked vet tables. Wide tables scroll inside their panels. |
| FUP-11 · Catalogue | Current behavior verified. Cat and dog returned Rabies vaccine, Other returned an empty preset list. The vet form allowed manual entry. The PO or veterinarian must decide whether the catalogue is sufficient. |

## Supplementary browser walkthroughs and visual review

Scripted interactions and visual inspection used synthetic fixtures. Desktop and mobile
captures were inspected across both themes. The following observations are scoped to
the tested forms and pages.

1. Invalid credentials returned 401 with readable English messages on both unified roles
   and the standalone vet login. The temporary-password form displayed the policy hint.
2. Owner creation showed confirmation and cleared the temporary password on close.
   A pet profile edit displayed a success alert and persisted after reload.
3. The vet catalogue loaded for both animals. The unscoped observation selector listed Mia.
   A mismatched owner and pet showed Retry and hid the profile in all three updated modules.
4. With the 30-day owner view selected, one symptom day appeared as 1 / 30 days in both themes.
5. Clinical details wrapped 240 uninterrupted characters at all six sizes and themes.
   Focus entered the dialog and returned to the trigger on Escape. A deliberate edit saved with confirmation.
6. Vaccination details passed the same long-note, focus, close and edit checks across the six layouts.

Date presentation differs by role. The owner uses abbreviated month names while the
vet view uses numeric day, month and year. Product review should confirm any required
cross-portal visual conventions, scheduling layout and vaccine scope. This review does
not certify exact design parity or full accessibility.

## Reproduction and sign-off

Follow the [browser commands](../../e2e/followup/README.md). Run the existing browser suite
separately with `python e2e/run_final.py`, the Django suite with
`python manage.py test --parallel 3` and the calendar suite with
`node --test frontend/tests/calendar-intervals.test.cjs`. The runner must be free to bind port 8001.
After integration, record the merged commit, its checks, outstanding design and catalogue
decisions and the PO verdict in #82.
