# Pawthy — Sprint 3 QA Verification Checklist

**Owner:** Sıla Gevrek | **Version:** 0.1 | **Status:** Proposed / Not Run  
**Basis:** Sprint 3 MVP Scope and Acceptance Criteria v0.1, Section 3; Sprint 3 Task Allocation and Implementation Plan.

Each row maps to a proposed MVP acceptance criterion. Test levels are planned, not executed. Record actual test identifiers, results, revision and evidence after implementation. `Not Run` means no verified execution, not failure or success. Use Pass / Fail / Blocked / Not Run when updating. Exact routes, response codes and test locations depend on the agreed implementation.

| MVP ID | Verification | Planned level | Result | Evidence |
|---|---|---|---|---|
| MVP-01.1 | Vet creates owner with name/phone; unique ID and persisted account | API / unit | Not Run | — |
| MVP-01.2 | Missing or invalid mandatory information rejected; no account created | API / unit | Not Run | — |
| MVP-01.3 | Owner and anonymous account creation denied | API | Not Run | — |
| MVP-01.4 | Multiple pets do not duplicate owner or change Owner ID | API / unit | Not Run | — |
| MVP-01.5 | Owner B cannot access Owner A contact information | API | Not Run | — |
| MVP-02.1 | Secure temporary password generated; shown once to vet; no email/SMS delivery | Unit / API / manual | Not Run | — |
| MVP-02.2 | Owner ID and temporary password authenticate | API | Not Run | — |
| MVP-02.3 | First-login-pending owner denied other protected actions until valid change | API | Not Run | — |
| MVP-02.4 | Mismatched/disallowed new passwords and invalid credentials rejected | Unit / API | Not Run | — |
| MVP-02.5 | Old temporary password fails after change; secure hash stored, not plaintext | Unit / API | Not Run | — |
| MVP-03.1 | Product roles distinguish veterinarian and pet owner | Unit / API | Not Run | — |
| MVP-03.2 | Owner B cannot access A's pets, diary or clinical records by list/detail/altered IDs | API | Not Run | — |
| MVP-03.3 | Only vet can create pet profiles and official medical records | API | Not Run | — |
| MVP-03.4 | Owner clinical create/edit/delete attempts denied; data unchanged | API | Not Run | — |
| MVP-03.5 | Vet can read diary but cannot change/delete owner entries | API | Not Run | — |
| MVP-03.6 | Anonymous/unauthorized operations fail server-side without protected data exposure | API | Not Run | — |
| MVP-04.1 | Vet creates pet only for existing owner; unique permanent Pet ID | Unit / API | Not Run | — |
| MVP-04.2 | Required identity fields validated; Other species manually specified; breed optional | Unit / API | Not Run | — |
| MVP-04.3 | Microchip Yes requires number; No permits none and displays None | Unit / API / manual | Not Run | — |
| MVP-04.4 | Multiple pets under one owner; other owner cannot see them | API | Not Run | — |
| MVP-04.5 | Estimated age indicated as approximate; owner identity-field writes denied | API / manual | Not Run | — |
| MVP-04.6 | Pet profile persists after logout/login | Integration | Not Run | — |
| MVP-05.1 | Owner creates diary only for own pet; pet and creator linked | API / unit | Not Run | — |
| MVP-05.2 | At least one symptom or non-empty note required; valid categories supported | Unit / API | Not Run | — |
| MVP-05.3 | Multiple same-day observations remain separate | API | Not Run | — |
| MVP-05.4 | Default current timestamp, past allowed, future rejected; separate creation timestamp | Unit / API | Not Run | — |
| MVP-05.5 | Normal / No Concerns conflicts with symptom selections; no daily entry required | Unit / API / manual | Not Run | — |
| MVP-05.6 | Owner and vet can view; vet cannot modify | API | Not Run | — |
| MVP-05.7 | Empty days not represented as healthy; no automated diagnoses | Manual / integration | Not Run | — |
| MVP-07.1 | Only vet creates registered-pet record; unique record ID and pet linkage | API / unit | Not Run | — |
| MVP-07.2 | Visit Date and Visit Type required; other listed fields optional | Unit / API | Not Run | — |
| MVP-07.3 | Routine record saves without diagnosis, treatment or medication | API | Not Run | — |
| MVP-07.4 | Multiple same-day records distinguishable | API | Not Run | — |
| MVP-07.5 | Saved record persists; vet and authorized owner retrieve it | API / integration | Not Run | — |
| MVP-07.6 | Owner clinical writes denied; diary and clinical records remain separate | API | Not Run | — |
| MVP-08.1 | Owner views own pet's available non-deleted records | API / manual | Not Run | — |
| MVP-08.2 | Records ordered newest-first | Unit / API | Not Run | — |
| MVP-08.3 | Populated fields visible; absent optional fields not misrepresented | API / manual | Not Run | — |
| MVP-08.4 | No owner write actions in UI; backend writes rejected | API / manual | Not Run | — |
| MVP-08.5 | Owner B denied access to Owner A medical history | API | Not Run | — |
| MVP-08.6 | Informative empty state when no records exist | API / manual | Not Run | — |

## Release evidence checklist

- [ ] Veterinarian login, owner creation and first-password change demonstrated.
- [ ] Pet registration, owner observation, vet read-only diary and clinical creation integrated.
- [ ] Owner read-only medical history and second-owner access denial verified.
- [ ] Persistent database data verified across logout/login.
- [ ] Automated unit tests executed; count and results recorded.
- [ ] Genuine >=50% code coverage measured over agreed application scope.
- [ ] Successful GitHub Actions run and coverage artifact linked to the submitted revision.
- [ ] Defects and blockers recorded; deferred SRS criteria remain in backlog.
- [ ] Independent PR review and submission revision/tag recorded.

## Current evidence

| Item | Status |
|---|---|
| Backend/test runner on develop | Not verified as runnable; dependency pending |
| Test results | Not Run |
| Coverage | Not Measured |
| CI run | No successful run verified |
| Final submission commit/tag | Pending |

Deferred full-story requirements include US-02 recovery/reset, US-04 photo/archive/edit workflows, US-05 owner edit/delete, US-07 veterinarian edit/soft-delete/restore, and authorization for later modules. Passing the MVP checks does not mean the full SRS stories are Done.
