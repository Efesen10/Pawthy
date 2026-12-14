# Pawthy — Sprint 3 Detailed Test Cases

**Owner:** Sıla Gevrek — Quality Assurance / Test Automation  
**Version:** 0.2 | **Status:** Automated Execution Completed / Final QA Pending  
**Related issue:** #33

## 1. Test design rules

Basis: Sprint 3 MVP Scope and Acceptance Criteria v0.1 (proposed), Sprint 3 Implementation Plan, QA Test Plan, Verification Checklist and Synthetic Test Data. Cases cover all 41 proposed P0 MVP IDs. They are implementation-independent specifications, not executable tests. U = unit/domain/model/serializer test; A = backend API test; I = integration test; M = manual/UI verification. Test types are planned and may be refined to match the actual architecture. Each row starts from an isolated baseline unless stated otherwise. Exact route, method, status, authentication and field mappings are pending the agreed backend contract. For denied operations, assert no protected information is returned and no unintended database mutation occurs. For unauthenticated denial use the agreed 401/403 behavior; for cross-owner objects use agreed 403/404 behavior. Do not accept arbitrary errors or a 2xx response with unauthorized data.

## 2. P0 case matrix

| Case | MVP ID | Level | Setup / action | Expected assertion | Result |
|---|---|---|---|---|---|
| TC-01 | MVP-01.1 | A/U | VET creates two owners with valid names and phones. | Two persisted accounts; different stable Owner IDs returned. | Not Run |
| TC-02 | MVP-01.2 | U/A | Submit each required field missing/blank; submit a confirmed-invalid phone. | Validation rejects each; no new account. | Not Run |
| TC-03 | MVP-01.3 | A | A and ANON attempt owner creation with otherwise valid input. | Both denied; no account created. | Not Run |
| TC-04 | MVP-01.4 | A/U | VET creates A1 and A2 for A; re-read A. | One owner remains; both pets linked; Owner ID unchanged. | Not Run |
| TC-05 | MVP-01.5 | A | B requests A's owner/contact information by identifier and through any applicable listing. | No A contact information exposed. | Not Run |
| TC-06 | MVP-02.1 | U/A/M | VET creates A; verify generation and one-time display; retrieve account again. | Secure generator used; temporary secret shown once, not returned later or sent by email/SMS; no secret in stored plaintext. | Not Run |
| TC-07 | MVP-02.2 | A | A_PENDING signs in with generated Owner ID and temporary password. | Authenticated first-login state; password-change flow available. | Not Run |
| TC-08 | MVP-02.3 | A | A_PENDING attempts protected pet, diary and clinical access before and after valid change. | Before change denied; permitted own-resource access after change. | Not Run |
| TC-09 | MVP-02.4 | U/A | Try wrong login credentials and separately mismatched/disallowed new passwords. | Invalid login rejected; invalid change does not clear pending state or grant access. | Not Run |
| TC-10 | MVP-02.5 | U/A | Complete valid change; start fresh sessions with old and new passwords; inspect stored representation safely. | Old password fails, new succeeds; configured secure hashing verified; no plaintext. | Not Run |
| TC-11 | MVP-03.1 | U/A | Check VET and owner role mapping and relevant permissions. | Defined product roles are veterinarian and owner; permission behavior differs as required. | Not Run |
| TC-12 | MVP-03.2 | A | A/B read own pets, diary and clinical records; exchange IDs in detail/nested requests and inspect lists. | Own resources visible; foreign resources absent/denied in both directions. | Not Run |
| TC-13 | MVP-03.3 | A | VET, A and B attempt pet and clinical creation using valid registered resources. | VET succeeds; owner writes denied and no data changes. | Not Run |
| TC-14 | MVP-03.4 | A | A attempts clinical create, update and delete on own pet. | No owner write succeeds; existing clinical record unchanged. | Not Run |
| TC-15 | MVP-03.5 | A | VET reads D_A1, then attempts update and delete. | Read succeeds; writes denied; original observation unchanged. | Not Run |
| TC-16 | MVP-03.6 | A | ANON and wrong-role callers exercise all implemented protected P0 operations. | Server-side denial; no private data or mutation. | Not Run |
| TC-17 | MVP-04.1 | U/A | VET creates pets for an existing owner, and separately attempts unknown owner ID. | Valid pets have distinct permanent Pet IDs; unknown owner rejected. | Not Run |
| TC-18 | MVP-04.2 | U/A | Omit each required identity field separately; test valid Cat/Dog, valid manually specified Other, invalid Other without text, and optional breed omission. | Required fields validated; confirmed life-stage/species rules enforced; breed optional. | Not Run |
| TC-19 | MVP-04.3 | U/A/M | Submit microchip Yes with/without valid number; No without number. | Yes requires number; No saves without number and displays None. | Not Run |
| TC-20 | MVP-04.4 | A | VET creates A1/A2 and B1; A/B list and retrieve pets. | A sees own two, B sees own one; no cross-owner visibility. | Not Run |
| TC-21 | MVP-04.5 | A/M | Read A2's estimated date/age; A attempts identity field edits. | Approximation indicated wherever age shown; owner writes denied. | Not Run |
| TC-22 | MVP-04.6 | I | Create A1, log out, sign in again with a fresh session, retrieve A1. | Same persisted profile and ID available. | Not Run |
| TC-23 | MVP-05.1 | U/A | A creates an observation for A1; B attempts creation for A1; A attempts spoofing creator if accepted in payload. | Own observation saved and linked to authenticated creator and pet; foreign/spoofed ownership cannot bypass checks. | Not Run |
| TC-24 | MVP-05.2 | U/A | Try supported symptom-only, note-only, both, and neither/whitespace-only note. | Valid combinations saved; empty combination rejected. | Not Run |
| TC-25 | MVP-05.3 | A | A adds D_A1 and D_A2 for A1 on the same day. | Two distinct persisted observations. | Not Run |
| TC-26 | MVP-05.4 | U/A | Omit observation time; submit past and future timestamps relative to controlled T; inspect creation time. | Default near T; past accepted; future denied; creation time separate. | Not Run |
| TC-27 | MVP-05.5 | U/A/M | Submit Normal / No Concerns with a symptom; inspect a day without entry. | Contradictory selection rejected; no compulsory daily entry. | Not Run |
| TC-28 | MVP-05.6 | A | A and VET read D_A1; VET attempts modification. | Both authorized reads succeed; VET cannot modify. | Not Run |
| TC-29 | MVP-05.7 | M/I | Inspect empty day and a recorded symptom in the integrated diary. | Empty day not marked healthy; no automated diagnosis presented. | Not Run |
| TC-30 | MVP-07.1 | U/A | VET creates record for A1; owner/anonymous and unknown-pet variants. | Valid record linked to registered pet with unique ID; invalid/unauthorized cases denied. | Not Run |
| TC-31 | MVP-07.2 | U/A | Omit Visit Date and Visit Type separately; test valid payload with optional fields omitted and populated. | Mandatory fields validated; listed optional fields not required. | Not Run |
| TC-32 | MVP-07.3 | A | VET creates routine visit without diagnosis, treatment or medication. | Record saved with those fields absent/empty per contract. | Not Run |
| TC-33 | MVP-07.4 | A | VET creates C_A_NEW and C_A_SAME on same visit date. | Both records distinguishable by ID and persisted. | Not Run |
| TC-34 | MVP-07.5 | A/I | Create record; reload after fresh sessions as VET and A. | Same stored record available to both authorized actors. | Not Run |
| TC-35 | MVP-07.6 | A | A attempts clinical creation/modification; create valid diary entry separately. | Clinical writes denied; diary and clinical records remain separate. | Not Run |
| TC-36 | MVP-08.1 | A/M | A views A1's available clinical history. If deletion is implemented, include a deleted-record fixture. | Own available records visible; deleted records excluded when applicable. Deferred deletion workflow is not required for this test. | Not Run |
| TC-37 | MVP-08.2 | U/A | Retrieve C_A_NEW and C_A_OLD with distinct visit dates. | Newest first; no unsupported same-day order assumed. | Not Run |
| TC-38 | MVP-08.3 | A/M | Read populated and sparse clinical records. | Populated fields visible; absent optional fields not represented as provided information. | Not Run |
| TC-39 | MVP-08.4 | A/M | A views clinical UI and sends create/update/delete requests independently of UI. | No owner write controls; backend denies writes; data unchanged. | Not Run |
| TC-40 | MVP-08.5 | A | B attempts A1 clinical list/detail with altered identifiers; verify B1 own history positive control. | A1 data denied/absent; own B1 access succeeds. | Not Run |
| TC-41 | MVP-08.6 | A/M | A selects A2, which has no clinical records. | Successful empty result according to contract; informative empty UI state. | Not Run |

## 3. Authorization regression matrix

| Operation | Veterinarian | Owner A (own A1) | Owner B (foreign A1) | Anonymous |
|---|---|---|---|---|
| Create owner account | Allow | Deny | Deny | Deny |
| Register pet for existing owner | Allow | Deny | Deny | Deny |
| Read A1 pet | Confirm vet read contract | Allow | Deny | Deny |
| Edit veterinarian-controlled pet identity | Deferred vet workflow | Deny | Deny | Deny |
| Create owner observation for A1 | Deny (owner-only diary creation) | Allow | Deny | Deny |
| Read A1 diary | Allow | Allow | Deny | Deny |
| Edit/delete A1 owner observation | Deny | Owner workflow deferred | Deny | Deny |
| Create A1 clinical record | Allow | Deny | Deny | Deny |
| Read A1 clinical record | Allow | Allow | Deny | Deny |
| Edit/delete A1 clinical record | Deferred vet workflow | Deny | Deny | Deny |

Repeat applicable owner operations with B1 as B's own resource and A as foreign owner. Run first-login-pending checks independently: A_PENDING must not reach other protected functionality until the required password change. For deferred write routes, confirm whether they exist; a globally absent route is not evidence of role-specific permission enforcement. Verify the API contract and implemented authorization before selecting expected response codes.

## 4. Implementation and evidence mapping

For each automated case, record the actual module/class/test method, MVP ID, status, execution date, tested commit SHA and evidence link. A single scenario may map to several test methods or levels; avoid duplicating execution merely to inflate coverage. Manual cases are separate from unit coverage. Test actual application logic, never a replacement implementation written only for coverage. Keep all results Not Run until executed. Report unresolved criteria and deferred full-SRS requirements separately.


## 5. Automated Test Traceability

**Baseline:** 13 December 2026
**Commit:** b39863ec72bd1cd246b0fa4532fccbfe2b79dfac

**CI Evidence:** [Successful CI Run](https://github.com/HUARGE/Pawthy/actions/runs/49120912289)

### 5.1 Owner Account and Authentication

Source: `accounts/tests.py` and `pets/tests.py`.

| Case | Existing Test Method | Status | Remaining Verification |
|---|---|---|---|
| TC-01 | test_vet_creates_owner, test_owner_ids_unique_and_not_derived_from_phone | Partial | Verify persistence and stable IDs for both accounts |
| TC-02 | test_phone_number_required, test_invalid_phone_rejected | Partial | Check all required fields and database side effects |
| TC-03 | test_anonymous_cannot_create_owner, test_owner_cannot_create_owner | Partial | Verify no unauthorized account is created |
| TC-04 | test_pet_creation_and_validation | Partial | Verify multiple pets and unchanged owner ID |
| TC-05 | test_list_forbidden_for_owner | Partial | Verify direct access to another owner's contact information |
| TC-06 | test_vet_creates_owner | Partial | Verify secure generation and one-time password disclosure |
| TC-07 | test_owner_first_login | Pass | None |
| TC-08 | test_anonymous_and_temporary_password_gate, test_real_bearer_login_and_password_change_flow | Partial | Verify clinical and diary access before and after password change |
| TC-09 | test_invalid_credentials_return_same_failure, test_confirmation_mismatch, test_weak_password_rejected | Partial | Verify pending state remains unchanged |
| TC-10 | test_change_password_flow | Partial | Verify stored password hashing after password change |

Partial indicates that existing automated tests cover
some, but not all, acceptance assertions.

Additional regression tests will be implemented for
the remaining verification gaps.

### 5.2 RBAC and Authorization

Sources: `accounts/tests.py`, `pets/tests.py`,
`pets/test_medical_records.py` and
`pets/test_medical_record_edit.py`.

| Case | Existing Test Method | Status | Remaining Verification |
|---|---|---|---|
| TC-11 | test_create_owner, test_vet_login_with_email, test_owner_first_login | Partial | Verify complete role-permission matrix |
| TC-12 | test_owner_isolation_and_lists | Partial | Verify bidirectional isolation across all resources |
| TC-13 | test_pet_creation_and_validation, test_vet_creates_minimal_record, test_owner_cannot_create_record | Partial | Verify both owners are denied and no database mutation occurs |
| TC-14 | test_owner_cannot_create_record, test_owner_cannot_edit | Partial | Verify delete behavior and unchanged clinical data |
| TC-15 | test_observations, test_observation_edit_delete_creator_pet_scope | Partial | Verify observation remains unchanged after denied writes |
| TC-16 | test_anonymous_and_temporary_password_gate, test_anonymous_cannot_create_owner, test_anonymous_cannot_edit | Partial | Verify all protected P0 endpoints |

### 5.3 Pet Registration

Source: `pets/tests.py`.

| Case | Existing Test Method | Status | Remaining Verification |
|---|---|---|---|
| TC-17 | test_pet_creation_and_validation | Partial | Verify permanent Pet IDs and database persistence |
| TC-18 | test_pet_creation_and_validation | Partial | Verify all required fields, valid Dog and Other species, and optional breed |
| TC-19 | test_pet_creation_and_validation, test_veterinarian_pet_patch_validates_merged_state | Partial | Verify valid microchip number during creation and UI display |
| TC-20 | test_owner_isolation_and_lists | Partial | Verify multiple pets per owner and bidirectional isolation |
| TC-21 | test_pet_creation_and_validation, test_veterinarian_pet_patch_validates_merged_state | Partial | Verify estimated age display and unchanged identity after denied edits |
| TC-22 | test_real_bearer_login_and_password_change_flow | Partial | Verify the same persisted pet ID and profile after logout and fresh login |

### 5.4 Health Observations

Source: `pets/tests.py`.

| Case | Existing Test Method | Status | Remaining Verification |
|---|---|---|---|
| TC-23 | test_observations, test_owner_isolation_and_lists | Partial | Verify persisted pet and creator association and no unauthorized database changes |
| TC-24 | test_observations | Partial | Verify combined symptom and note submission |
| TC-25 | test_catalogue_and_date_filter_pagination | Partial | Verify two distinct observations persisted on the same day |
| TC-26 | test_observations, test_catalogue_and_date_filter_pagination | Partial | Verify default observation time and separate creation timestamp |
| TC-27 | test_observations | Partial | Verify that daily observation entry is not compulsory |
| TC-28 | test_observations, test_observation_edit_delete_creator_pet_scope | Partial | Verify successful owner read and unchanged data after denied veterinarian writes |
| TC-29 | No matching automated UI test identified | Not Run | Verify empty-day display and absence of automated diagnosis in the integrated diary |

### 5.5 Clinical Records

Sources: `pets/test_medical_records.py` and
`pets/test_medical_record_edit.py`.

| Case | Existing Test Method | Status | Remaining Verification |
|---|---|---|---|
| TC-30 | test_vet_creates_minimal_record, test_owner_cannot_create_record, test_anonymous_cannot_create_record, test_unknown_pet_returns_404 | Partial | Verify unique record ID and database state after all denied requests |
| TC-31 | test_visit_date_and_type_required, test_vet_creates_minimal_record, test_vet_creates_full_record | Partial | Verify each mandatory field independently |
| TC-32 | test_vet_creates_minimal_record | Partial | Explicitly verify empty treatment and medication fields |
| TC-33 | test_multiple_records_same_pet_same_date_allowed | Pass | None |
| TC-34 | test_owner_sees_own_pet_records | Partial | Verify the same persisted record after fresh veterinarian and owner sessions |
| TC-35 | test_owner_cannot_create_record, test_owner_cannot_edit | Partial | Verify clinical and diary records remain separate |

### 5.6 Clinical History

Sources: `pets/tests.py`, `pets/test_medical_records.py`
and `pets/test_medical_record_edit.py`.

| Case | Existing Test Method | Status | Remaining Verification |
|---|---|---|---|
| TC-36 | test_owner_sees_own_pet_records, test_deleted_records_are_not_listed | Partial | Verify clinical history display in the owner UI |
| TC-37 | test_clinical_read_only_newest_first_and_soft_delete | Pass | None |
| TC-38 | test_vet_creates_full_record, test_owner_sees_own_pet_records | Partial | Verify populated and empty optional fields in clinical history |
| TC-39 | test_owner_cannot_create_record, test_owner_cannot_edit | Partial | Verify delete restrictions and absence of owner write controls |
| TC-40 | test_other_owner_cannot_see_records, test_clinical_read_only_newest_first_and_soft_delete | Partial | Verify foreign record detail access and own history positive control |
| TC-41 | test_clinical_read_only_newest_first_and_soft_delete | Partial | Verify empty clinical history UI state |

### 5.7 Traceability Summary

All 41 planned P0 test cases have been reviewed against
the existing automated test suite.

Partial cases require additional regression tests or
manual verification. Not Run cases require execution.

Final QA approval remains pending until the identified
verification gaps are resolved and CI is rerun.


## 6. Updated QA Regression Execution Results

**Execution Date:** 14 December 2026  
**Branch Commit:** f95a86efb8586998850096cca85b3f9cd0f048d0  
**Tested Merge Commit:** db0fbf5ad37b6dba7502ec5c1a4785de8f790833  
**CI Run:** 43

[CI Execution Evidence](https://github.com/HUARGE/Pawthy/actions/runs/49292984348)

This section supersedes the preliminary results in
Sections 2 and 5. Earlier results are retained for
historical traceability.

### 6.1 Additional Account Regression Tests

Source: `accounts/test_qa_regression.py`

| Test Method | Related Case | Execution Result |
|---|---|---|
| test_default_password_length | TC-06 | Pass |
| test_custom_password_length | TC-06 | Pass |
| test_password_uses_secure_generator | TC-06 | Pass |
| test_distinct_and_stable_owner_ids | TC-01 | Pass |
| test_temporary_password_is_not_stored_as_plaintext | TC-06 | Pass |
| test_required_fields_and_no_database_mutation | TC-02 | Pass |
| test_unauthorized_creation_has_no_side_effects | TC-03 | Pass |
| test_owner_cannot_access_foreign_contact_details | TC-05 | Pass |
| test_invalid_password_change_preserves_pending_state | TC-09 | Pass |
| test_changed_password_is_securely_stored | TC-10 | Pass |

### 6.2 Additional Pet and Clinical Regression Tests

Source: `pets/test_qa_regression.py`

| Test Method | Related Case | Execution Result |
|---|---|---|
| test_required_identity_fields | TC-18 | Pass |
| test_breed_is_optional | TC-18 | Pass |
| test_microchip_number_required_when_yes | TC-19 | Pass |
| test_valid_microchip_number_is_accepted | TC-19 | Pass |
| test_future_birth_date_is_rejected | TC-18 | Pass |
| test_combined_symptom_and_note_is_valid | TC-24 | Pass |
| test_empty_observation_is_invalid | TC-24 | Pass |
| test_normal_cannot_include_symptoms | TC-27 | Pass |
| test_default_observation_time | TC-26 | Pass |
| test_required_visit_fields_independently | TC-31 | Pass |
| test_optional_clinical_fields_can_be_omitted | TC-31 | Pass |
| test_multiple_pets_keep_same_owner_id | TC-04, TC-17, TC-20 | Pass |
| test_bidirectional_owner_isolation | TC-12, TC-20, TC-40 | Pass |
| test_denied_pet_edit_preserves_identity | TC-21 | Pass |
| test_foreign_observation_has_no_side_effects | TC-23 | Pass |
| test_same_day_observations_are_persisted | TC-23, TC-25 | Pass |
| test_vet_cannot_modify_owner_observation | TC-15, TC-28 | Pass |
| test_clinical_and_diary_records_remain_separate | TC-35 | Pass |
| test_minimal_clinical_record_persistence | TC-30, TC-32 | Pass |
| test_empty_clinical_history_response | TC-41 | Pass |

### 6.3 Updated Acceptance Case Status

The following statuses reflect the current QA
verification checklist and CI evidence.

| Case | Status |
|---|---|
| TC-01 | Pass |
| TC-02 | Pass |
| TC-03 | Pass |
| TC-04 | Pass |
| TC-05 | Pass |
| TC-06 | Partial |
| TC-07 | Pass |
| TC-08 | Partial |
| TC-09 | Pass |
| TC-10 | Pass |
| TC-11 | Partial |
| TC-12 | Partial |
| TC-13 | Partial |
| TC-14 | Partial |
| TC-15 | Pass |
| TC-16 | Partial |
| TC-17 | Pass |
| TC-18 | Partial |
| TC-19 | Partial |
| TC-20 | Pass |
| TC-21 | Partial |
| TC-22 | Partial |
| TC-23 | Pass |
| TC-24 | Pass |
| TC-25 | Pass |
| TC-26 | Partial |
| TC-27 | Partial |
| TC-28 | Pass |
| TC-29 | Not Run |
| TC-30 | Partial |
| TC-31 | Pass |
| TC-32 | Pass |
| TC-33 | Pass |
| TC-34 | Partial |
| TC-35 | Pass |
| TC-36 | Partial |
| TC-37 | Pass |
| TC-38 | Partial |
| TC-39 | Partial |
| TC-40 | Partial |
| TC-41 | Partial |

### 6.4 Automated Execution Summary

| Metric | Result |
|---|---:|
| Planned P0 Acceptance Cases | 41 |
| Additional QA Unit Tests | 14 |
| Additional Database Tests | 2 |
| Additional API Tests | 14 |
| Total Additional QA Tests | 30 |
| Total Automated Tests Executed | 135 |
| Passed Automated Tests | 135 |
| Failed Automated Tests | 0 |
| Full-Suite Line Coverage | 94.86% |
| Minimum Coverage Requirement | 50% |

### 6.5 Remaining Verification

- Complete remaining authorization assertions.
- Verify persistence across fresh login sessions.
- Complete manual UI acceptance checks.
- Verify temporary password disclosure behavior.
- Unit-only coverage measurement completed: 51.45% (PASS).
- Complete final defect and blocker review.
- Obtain independent pull request approval.

### 6.6 Conclusion

All 30 additional QA regression tests passed within
the complete 135-test automated suite.

Individual test results are inferred from successful
aggregate CI execution and test source mapping.

The full-suite coverage threshold has been exceeded.

Passing automated tests does not imply that every
planned acceptance criterion has been fully verified.

Automated Test Execution: PASS

Full-Suite Coverage Threshold: PASS

Final QA Approval: PENDING


## 7. Extended Unit Test Execution and Traceability

**Execution Date:** 14 December 2026  
**Branch:** feature/33-qa-execution-evidence  
**Branch Commit:** 8706509  
**CI Run:** 51  
**Related Issue:** #33  
**Related Pull Request:** #59

### 7.1 Accounts Extended Unit Tests

Source: `accounts/test_qa_unit_extended.py`

| Test Class | Tests | Related P0 Cases | Result |
|---|---:|---|---|
| LoginValidationUnitTests | 5 | TC-07, TC-09 | Pass |
| OwnerValidationUnitTests | 5 | TC-01, TC-02, TC-06 | Pass |
| PasswordValidationUnitTests | 5 | TC-08, TC-09, TC-10 | Pass |
| AccountPermissionUnitTests | 7 | TC-08, TC-11, TC-13, TC-16 | Pass |
| Total | 22 | | Pass |

Verified unit-level behavior includes:

- Owner and veterinarian login input validation.
- Missing and conflicting login identifiers.
- Phone number normalization and validation.
- Owner response representation.
- Temporary password response representation.
- Current password and confirmation validation.
- Weak password rejection.
- Role-based permission decisions.
- First-login password-change permission gates.

### 7.2 Pets Extended Unit Tests

Source: `pets/test_qa_unit_extended.py`

| Test Class | Tests | Related P0 Cases | Result |
|---|---:|---|---|
| PetValidationExtendedUnitTests | 7 | TC-18, TC-19, TC-21 | Pass |
| PetUpdateExtendedUnitTests | 10 | TC-18, TC-19, TC-21 | Pass |
| ObservationExtendedUnitTests | 6 | TC-24, TC-26, TC-27 | Pass |
| ClinicalValidationExtendedUnitTests | 1 | TC-30, TC-31 | Pass |
| PetPermissionExtendedUnitTests | 8 | TC-11, TC-13, TC-14, TC-15, TC-16, TC-28, TC-39 | Pass |
| Total | 32 | | Pass |

Verified unit-level behavior includes:

- Species and life-stage validation.
- Other species description requirements.
- Estimated age calculation.
- Microchip status and number consistency.
- Partial pet update validation.
- Observation symptom and description validation.
- Notes-only and Normal / No Concerns observations.
- Future observation timestamp rejection.
- Future clinical visit date rejection.
- Role-based read and write permission decisions.

### 7.3 Vaccinations Extended Unit Tests

Source: `vaccinations/test_qa_unit_extended.py`

| Test Class | Tests | Result |
|---|---:|---|
| VaccinationValidationUnitTests | 6 | Pass |
| VaccinationReminderUnitTests | 8 | Pass |
| Total | 14 | Pass |

Verified unit-level behavior includes:

- Vaccination input validation.
- Administration date validation.
- Next due date validation.
- Optional due dates.
- Previous vaccination identifier validation.
- Upcoming, due-today and overdue reminder states.
- Completed and discontinued reminder states.
- Reminder behavior for deceased pets.
- Previous reminder completion.

These tests provide supplementary regression coverage
for the implemented vaccination module. They are not
counted as additional P0 acceptance cases.

### 7.4 Final Automated Execution Summary

| Metric | Result |
|---|---:|
| Planned P0 Acceptance Cases | 41 |
| Initial QA Unit Tests | 14 |
| Extended QA Unit Tests | 68 |
| Total QA Unit Tests Added | 82 |
| Additional Database and Model Tests | 2 |
| Additional API and Authorization Tests | 14 |
| Total Additional QA Tests | 98 |
| Total Automated Tests Executed | 203 |
| Passed Automated Tests | 203 |
| Failed Automated Tests | 0 |
| Test Errors | 0 |
| Skipped Tests | 0 |
| Local Unit-Only Line Coverage | 51.45% |
| Full-Suite Line Coverage | 95.14% |
| Minimum Coverage Requirement | 50% |
| GitHub Actions CI Status | Success |

### 7.5 Coverage Progress

| Measurement Stage | Unit-Only Line Coverage |
|---|---:|
| Initial measurement | 43.70% |
| Accounts extension | 46.23% |
| Pets extension | 48.99% |
| Vaccinations extension | 51.45% |

The minimum unit test coverage requirement has been
achieved without reducing the measured source scope.

### 7.6 Remaining Acceptance Verification

The additional unit tests strengthen the evidence
for the related P0 cases but do not independently
verify every API, integration or manual assertion.

The following verification activities remain open:

- Complete remaining P0 authorization assertions.
- Verify temporary password disclosure behavior.
- Complete fresh-session persistence checks.
- Verify estimated age and microchip UI presentation.
- Verify empty-day diary behavior.
- Verify clinical history presentation.
- Complete remaining clinical record authorization checks.
- Complete final defect and blocker review.
- Obtain independent pull request approval.

TC-29 remains Not Run pending integrated UI verification.

Existing acceptance case statuses in Section 6.3
remain applicable until further evidence is recorded.

### 7.7 Final Automated QA Assessment

All 68 extended unit tests passed.

All 98 additional QA tests passed within the complete
203-test automated suite.

Unit-only coverage was measured locally.
Full-suite coverage was confirmed by GitHub Actions.

No automated test failures were observed.

A non-blocking Node.js 20 deprecation warning was
reported by GitHub Actions.

**Automated Test Execution: PASS**

**Unit-Only Coverage Threshold: PASS**

**Full-Suite Coverage Threshold: PASS**

**Final QA Approval: PENDING**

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

