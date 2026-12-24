# Sprint 4 final backend candidate — verification record
24 December 2026 · Efe's technical work · Candidate based on HUARGE/Pawthy main 5a94c0bc0c14324eda123662deab2d301ebbf274.

## Observed results (local, SQLite, normal Django password validators and hashers)
| Check | Result |
|---|---|
| Upstream snapshot integrity | 201/201 Git blob SHA-1 values matched |
| Pre-change Django tests, unmodified upstream main | 231/231 passed (175.213 s) |
| Candidate final full Django suite | 243/243 passed (67.682 s, parallel 4) |
| New targeted API tests | 12/12 passed (4.537 s before final backward compatibility tweak; covered again by final full suite) |
| Reminder compatibility regression | 8/8 passed after keeping owner read_at out of vet response |
| Existing calendar JS tests | 4/4 passed (node --test frontend/tests/calendar-intervals.test.cjs) |
| Django system check | no errors |
| makemigrations --check --dry-run | no changes detected |
| Fresh SQLite migrate | all migrations applied; synthetic fixture created |
| OpenAPI YAML | 43 paths, 66 unique operations, 365 local references resolved |
| Browser E2E | blocked: local Chromium wrapper points at missing /usr/lib/chromium/chromium; 0 executed. Not a successful test. |
| MySQL concurrency / CI / SonarQube / PO sign-off | not rerun / pending |

Commands: install requirements, python manage.py migrate --noinput, python manage.py test --parallel 4 --noinput, node --test frontend/tests/calendar-intervals.test.cjs. Environment had working Django 6.1.4, DRF 3.18.3, Pillow 13.0.0; package installed in project requirements. Original PO finding counts aren't replaced with automated-test numbers.

## Traceability / residual risk
| Package | Implementation / evidence | Pending |
|---|---|---|
| #64/S4-02,10 | Prior strict scheduling retained; transactionally durable owner-only notices, failed/no-op change assertions, read acknowledgement | Owner UI integration, MySQL locking, end-to-end PO review |
| #66/S4-04 | Existing statistics tests pass unchanged | Frontend charts, filters and role integration retest |
| #70/S4-08 | Old token invalid, new credentials accepted, archive filter stays valid; stale logout only revokes own token | Original incident not reproduced; browser stale-request and controlled expiry/lockout retest |
| #50/S4-03,15 | Owner-only reminder read, archive suppresses owner active feed separately, due change resets read, seven-day tests pass | PO/vet catalogue approval and complete UI/history |
| S4-09,14 | Notes, contact and separate photo routes; auth, role, owner isolation, image validation and replacement | UI fetch/authenticated blob integration; media limits and MySQL storage review |
| S4-11,12 | Saved per-account theme and first terminal guided-tour status; two owners and vet denial | Migrating old local-only tour completion cannot be inferred, UI across-device login/replay |
| S4-13 | Recoverable clinical records, audit events, idempotent delete/restore and no cascade | Vet confirmation, deleted-list UI and QA |
| S4-15,16 | Archive and clinical status independent; exact active nonarchived birthday only | Canonical truly unknown DOB representation/leap-day policy; UI greeting |

Final PO and QA acceptance must use one synced integrated commit. No historical report statuses were edited. Do not close #82 solely on these results. The branch must be compared against current develop after main synchronization; then split focused reviews or coordinate combined integration review. See architecture, handoff and defense notes for decisions and residual risks.
