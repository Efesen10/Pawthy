# Pawthy — Sprint 3 MVP Scope & Acceptance Criteria

**Project:** Pawthy — Pet Health Portal  
**Course:** BM321 Software Engineering · Team 10  
**Document owner:** Product Owner / Requirements Engineer  
**Version:** 0.2 (Sprint 3 planning baseline update)  
**Status:** **SPRINT 3 PLANNING BASELINE — IMPLEMENTATION REVIEWED; FINAL QA AND RELEASE ACCEPTANCE PENDING**  
**Sprint 3 submission deadline:** 14 December 2026  
**Review update:** 13 December 2026  
**Requirements baseline:** Final Sprint 2 SRS, Sections 3.1–3.14 and 7.3–7.8 (US-01–US-14). No changes to the approved product requirements are proposed by this document.

**Sprint 3 outcome reference:** [Product Owner Acceptance Review v0.4](sprint-reports/Pawthy_Sprint3_Product_Owner_Acceptance_Review_v0.4.md)

**Document note:** This document preserves the original Sprint 3 MVP scope, priorities, and acceptance criteria. Planning-time questions and checklists below remain historical planning records, not current open-task statuses. Actual implementation evidence, manual verification results, and remaining acceptance items are recorded in the separate Product Owner Acceptance Review.

> **Important distinction:** The scope below defines **Sprint 3 MVP implementation slices**, not a replacement for the full Sprint 2 SRS. A partially implemented User Story must **not** be marked fully Done unless **all** of its original SRS acceptance criteria are met. Any deferred criteria remain in the Product Backlog. Estimates, technical feasibility, owners, and the final sprint commitment require team review.

## 1. Purpose and MVP success condition

Sprint 3 must deliver a **working, integrated first MVP** with functioning frontend, backend, persistent data, authentication and authorization. It must also include (1) an automated GitHub Actions continuous-integration pipeline and (2) automated unit tests demonstrating **at least 50% code coverage**. A UI-only mock-up or successful screenshots are not sufficient.

**Minimum end-to-end demonstration:**

1. The veterinarian signs in to an authorized account.
2. The veterinarian creates a Pet Owner account and receives the one-time temporary password.
3. The owner signs in with the Owner ID and temporary password, and is required to choose a new password.
4. The veterinarian creates a pet profile associated with that owner.
5. The owner views their own pet and creates a health observation.
6. The veterinarian views that observation without modifying it and creates a clinical record for the same pet.
7. The owner views the clinical record, without edit/delete permissions.
8. A second test owner is denied access to the first owner's pet, diary, and clinical data.
9. The team demonstrates a successful CI run and an automated unit-test coverage report of **at least 50%**.

Use synthetic demonstration data, not real pet-owner medical or contact information.

## 2. Proposed Sprint 3 priorities

These are **implementation sequence priorities for Sprint 3**, not revisions to the SRS Must/Should/Could ranking.

|Sprint priority|User Story|MVP treatment|Dependency|
|-|-|-|-|
|**P0 — first working MVP**|US-01 — Create Pet Owner Accounts|Core account creation and validation|Authentication and database baseline|
|**P0**|US-02 — First Login & Password Management|Temporary-password activation and mandatory change|US-01|
|**P0**|US-03 — Role-Based Access Control|Server-side permissions for all implemented MVP endpoints|US-01, US-02|
|**P0**|US-04 — Manage Pet Profiles|Vet registration; owner-specific read-only access|US-01, US-03|
|**P0**|US-05 — Record Health Observations|Owner creates/views observations; vet read-only|US-03, US-04|
|**P0**|US-07 — Manage Clinical Records|Vet creates/views records with required data|US-03, US-04|
|**P0**|US-08 — View Clinical Records|Owner-specific read-only medical history|US-07|
|**P1 — if P0 is stable and time remains**|US-09 — Manage Vaccination Records|Basic vet-managed record and owner view|US-04, US-07|
|**P1**|US-11 — Manage Clinic Availability|Basic vet-managed availability and owner-safe display|US-03|
|**P1**|US-12 — Manage Scheduled Appointments|Veterinarian-entered appointments only; no owner booking|US-04, US-11|
|**P1**|US-10 — View Vaccination Reminders|In-app reminders based on recorded due dates|US-09|
|**P2 — defer if needed**|US-06 — Review Health Diary History|Advanced calendar, filters, and statistics|US-05|
|**P2**|US-13 — Switch Interface Theme|Light/Dark Mode|Frontend readiness|
|**P2**|US-14 — First-Time Owner Guided Tour|Onboarding tour|US-02 and owner UI|

**Scope guardrails from the SRS:** One clinic with one veterinarian/administrator; separate Pet Owner role; no public owner registration; no owner-side online appointment booking; no automated diagnosis; no email/SMS reminders; pet owners cannot change veterinarian-controlled clinical data.

## 3. Proposed MVP acceptance criteria (P0 slices)

Acceptance criteria below are derived from the final Sprint 2 SRS. The **MVP IDs** below are sprint-specific checks; they do not replace the SRS's existing FR/AC identifiers.

### US-01 — Create Pet Owner Accounts

**In scope:** Vet-only creation of owner accounts with required name and phone, unique fixed Owner ID, and owner-to-pet association support.  
**SRS basis:** FR-01.1–FR-01.9; Section 3.1 acceptance criteria.

* **MVP-01.1:** Given an authenticated veterinarian, when a valid full name and phone number are provided, a new owner account is saved and a unique Owner ID is displayed.
* **MVP-01.2:** Given missing or invalid mandatory owner information, the system rejects creation and indicates the problem.
* **MVP-01.3:** A Pet Owner or unauthenticated visitor cannot create an owner account, including by directly requesting the backend endpoint.
* **MVP-01.4:** Creating multiple pet profiles under the same owner does not create additional owner accounts or change their Owner ID.
* **MVP-01.5:** Another Pet Owner cannot access the new owner's contact information.

### US-02 — First Login & Password Management

**In scope:** Secure temporary-password issuance, Owner ID login, forced first-change flow, credential invalidation.  
**SRS basis:** FR-02.1–FR-02.9; Section 3.2 acceptance criteria.

* **MVP-02.1:** On successful vet-created owner-account registration, a secure random temporary password is generated and shown **once** to the veterinarian, not sent by email/SMS.
* **MVP-02.2:** The owner can authenticate using the assigned Owner ID and temporary password.
* **MVP-02.3:** Until a compliant new password is set and confirmed, the owner cannot access other protected application functions.
* **MVP-02.4:** Mismatched, disallowed, or invalid credentials are rejected without granting access.
* **MVP-02.5:** After successful password change, the old temporary password cannot be reused to sign in; passwords are stored using secure password hashing, not plaintext.

**Full-story requirements not yet committed to the first MVP slice:** 'Forgot your password?' clinic-contact panel and veterinarian-led password reset/recovery flow (SRS FR-02.10–FR-02.13). **Security note:** no insecure shortcut or hardcoded user passwords should replace those workflows.

### US-03 — Role-Based Access Control

**In scope:** Two roles and backend authorization for **all implemented P0 actions**.  
**SRS basis:** FR-03.1–FR-03.7, FR-03.9, FR-03.12; Section 3.3 permission matrix and acceptance criteria.

* **MVP-03.1:** The system distinguishes exactly the defined product roles: Veterinarian (Administrator) and Pet Owner.
* **MVP-03.2:** Owners can access only their own pet profiles and related diary/clinical records; a second owner cannot read another owner's records by changing URLs or IDs.
* **MVP-03.3:** Only the veterinarian can create clinic/medical records and pet profiles.
* **MVP-03.4:** Pet Owners cannot create, edit, or delete official clinical records through either UI or backend requests.
* **MVP-03.5:** The veterinarian can read owner diary entries but cannot change or delete owner-created observations.
* **MVP-03.6:** Unauthenticated or unauthorized operations fail on the **server side** without exposing protected information.

**Remaining full-story criteria:** authorization for later modules (vaccination, clinic calendar, photo permissions, owner phone editing) must be added and tested when those modules are implemented; they are **not** waived.

### US-04 — Manage Pet Profiles

**In scope:** Vet registration of a pet attached to an existing owner; required identity fields and validation; owner read-only view.  
**SRS basis:** FR-04.01–FR-04.12, FR-04.18–FR-04.20; AC-04.01–AC-04.04, AC-04.09.

* **MVP-04.1:** A veterinarian can create a pet profile only under an existing Pet Owner account; the saved pet receives a unique permanent Pet ID.
* **MVP-04.2:** Registration captures the SRS-required identity information: pet name, species (Cat, Dog, or manually specified Other), sex, species-appropriate life stage, birth date with Exact/Estimated classification, and microchip status; breed remains optional.
* **MVP-04.3:** If the microchip status is Yes, saving without a microchip number fails; if No, a number is not required and the profile indicates None.
* **MVP-04.4:** One owner can have multiple separate pet profiles, and only the corresponding owner can view them.
* **MVP-04.5:** Estimated birth dates are identified as approximate where an age is shown; owners cannot edit veterinarian-controlled identity information.
* **MVP-04.6:** Profiles remain available after logout and login (persistent storage).

**Later full-story criteria (unless the team explicitly pulls them forward):** official/personal photo handling, pet archive/deceased workflows, birthday greetings, and complete vet profile-edit flows. The original SRS obligations remain open.

### US-05 — Record Health Observations

**In scope:** Owner creates and views valid diary entries for an associated pet; veterinarian can review them.  
**SRS basis:** FR-05.1–FR-05.6, FR-05.8–FR-05.15; Section 3.5 acceptance criteria.

* **MVP-05.1:** An authenticated owner can record an observation only for a pet associated with their Owner ID. Each entry is linked to both pet and creator.
* **MVP-05.2:** An entry supports SRS-defined symptom categories and optional free-text notes; it must contain at least one symptom or a non-empty note.
* **MVP-05.3:** Multiple observations may be added for the same pet on the same day, and each remains a separate record.
* **MVP-05.4:** Observation date/time defaults to the current date/time; past timestamps are allowed, but future timestamps are rejected. Creation timestamp remains separate.
* **MVP-05.5:** 'Normal / No Concerns' cannot be combined with symptom selections; no entry is required on days without observations.
* **MVP-05.6:** The owner can view their saved observations; the veterinarian can view them but cannot modify them.
* **MVP-05.7:** Empty days are not presented as proof that a pet was healthy; the system does not make automated diagnoses.

**Full-story criterion proposed to follow after the first demo slice:** owner edit/delete of their own observations (FR-05.7). This is **still required before US-05 can be marked fully Done**. Advanced analytics belong to US-06.

### US-07 — Manage Clinical Records

**In scope:** Veterinarian creates and views clinical records for registered pets; the underlying data supports an owner's read-only history.  
**SRS basis:** FR-07.01–FR-07.07, FR-07.10–FR-07.16; AC-07.01–AC-07.03, AC-07.06–AC-07.07.

* **MVP-07.1:** Only the authenticated veterinarian can create a clinical record for a registered pet; each record has a unique ID and is linked to that pet.
* **MVP-07.2:** Visit Date and Visit Type are required; reason, findings, diagnosis, treatment, medication, and notes are optional.
* **MVP-07.3:** Saving a routine record without diagnosis, treatment, or medication succeeds when the required fields are valid.
* **MVP-07.4:** More than one clinical record may be saved for the same pet on the same day, and the records remain distinguishable.
* **MVP-07.5:** A saved clinical record persists and can be retrieved by the veterinarian and by the authorized owner through the read-only view.
* **MVP-07.6:** An owner cannot create or modify clinical records; owner diary observations remain separate from clinical records.

**Later full-story criteria (unless explicitly pulled forward):** veterinarian edit, confirmed deletion/soft-delete, restoration/audit behavior where required by the final SRS. These are not waived.

### US-08 — View Clinical Records

**In scope:** Pet-owner read-only medical history, including access isolation.  
**SRS basis:** FR-08.01–FR-08.07; AC-08.01–AC-08.08.

* **MVP-08.1:** Given an authenticated owner selecting their own pet, available non-deleted clinical records are visible.
* **MVP-08.2:** Records are ordered from newest to oldest.
* **MVP-08.3:** All populated clinical fields are visible; missing optional fields are not misrepresented as provided medical information.
* **MVP-08.4:** The owner has no create, edit, or delete actions for veterinary records, and backend requests for those actions are rejected.
* **MVP-08.5:** The owner cannot access medical records belonging to another owner's pet.
* **MVP-08.6:** If there are no records, the page displays an informative empty state.

## 4. Definition of MVP readiness and completion

The **Sprint 3 MVP demonstration** is ready when all of the following have evidence:

* The minimum user flow in Section 1 completes with working, integrated frontend/backend and persistent database data.
* P0 MVP-specific acceptance checks have been verified, including **negative authorization tests** for a second owner.
* GitHub Actions runs an automated CI workflow on the team's agreed target events/branches, with a recorded successful run for the submitted revision.
* Automated unit tests produce an identifiable coverage report **>= 50%**, with the coverage denominator/tool and tested component(s) reported accurately. Do not claim passing coverage until a real run exists.
* Sprint 3 artifacts, issues, PRs, reviewer evidence, and a release/tag point to the same submitted revision.
* Known missing **full SRS acceptance criteria** are explicitly tracked as backlog items, not marked Done.

A unit-test coverage percentage is **not** the percentage of User Stories that have tests. QA and development must agree on an appropriate, transparent measurement scope and report it accurately.

## 5. Technical hand-off questions (for lead arch, developers, QA, DevOps)

|Decision / question|Requested from|Status|
|-|-|-|
|Can the seven P0 **MVP slices** be implemented and integrated by 14 December? What needs further slicing?|Architect + developers|Pending|
|What are the frontend/backend/database dependencies, and which APIs or decisions require alignment with OpenAPI v0.6.3?|Architect + developers|Pending|
|Who owns implementation and review for each MVP slice? What are the revised estimates?|Scrum Master + developers|Pending|
|Which of the deferred **full-story criteria** can realistically be included before the deadline?|PO + architect + developers|Pending|
|Are the criteria testable? What automated unit tests and negative authorization cases will be added?|QA + developers|Pending|
|How will the >=50% coverage be measured, reported, and linked in GitHub?|QA + developers|Pending|
|Which GitHub Actions events/jobs run tests and coverage checks, and where will the run evidence appear?|DevOps + developers|Pending|
|What MVP demo environment, sample data, and release/tag workflow will be used?|DevOps + Scrum Master|Pending|

## 6. Review and change log

|Version|Status|Change|Sign-off|
|-|-|-|-|
|0.1|Proposed|Initial Sprint 3 P0/P1/P2 scope, MVP-specific acceptance checks, demo path and technical-review questions. Based on final Sprint 2 SRS.|Pending team review|
|0.2|Planning baseline updated|Preserved the original scope and acceptance criteria; linked the subsequent PO acceptance review; clarified remaining QA and release-verification status.|Final QA/release sign-off pending|

**Review update (13 December 2026):** The core MVP user flow was manually reviewed by the Product Owner on 13 December, and positive team feedback on the separate Acceptance Review has been reported. Further QA checks, unit-only coverage evidence, and final release acceptance remain pending. The original Sprint 2 SRS requirements have not been changed by this update. Refer to the linked Acceptance Review for results; do not interpret the historical proposed criteria below as a claim that every requirement passed.
