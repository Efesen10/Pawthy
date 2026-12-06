# Pawthy — Sprint 3 Detailed Test Cases

**Owner:** Sıla Gevrek — Quality Assurance / Test Automation  
**Version:** 0.1 | **Status:** Proposed / Not Run  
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
