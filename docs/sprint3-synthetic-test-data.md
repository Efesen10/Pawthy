# Pawthy — Sprint 3 Synthetic Test Data

**Owner:** Sıla Gevrek — Quality Assurance / Test Automation  
**Version:** 0.1 | **Status:** Fixture design only — Not Run  
**Related issue:** #33

## 1. Purpose and baseline

This dataset supports the seven proposed P0 MVP slices and the two-owner isolation demonstration. It is a logical fixture specification, not a Django fixture or API payload. Actual model names, field names, enum values, identifier types, phone format and authentication mechanisms must be mapped to the implemented backend and agreed contract. All labels and values below are synthetic and must remain in an isolated test database.

## 2. Accounts

| Alias | Synthetic display name | Role | Initial state | Purpose |
|---|---|---|---|---|
| VET | QA Veterinarian | Veterinarian (Administrator) | Active | Authorized creation and diary review |
| A | QA Owner Alpha | Pet Owner | Active, password changed | Own-resource access and valid owner actions |
| B | QA Owner Beta | Pet Owner | Active, password changed | Cross-owner denial and independent positive controls |
| A_PENDING | QA Owner Alpha (separate first-login test state) | Pet Owner | Temporary password issued, change required | Mandatory first-password change |
| ANON | No account | Unauthenticated | No credentials | Unauthenticated denial |

A_PENDING is an alternate state of A in an independent test, not an additional persistent owner in the core dataset. Create A and B with two distinct synthetic, valid-format phone values agreed with the backend owner; use placeholders PHONE_A and PHONE_B until the validation rules are known. Do not send SMS/email or contact real people. Obtain actual Owner IDs from the application; aliases A/B are not submitted IDs. Use the project's account factory/creation logic and password hashing API. Generate test-only valid passwords at runtime, never use production credentials or commit plaintext temporary passwords. For first-login tests capture the generated temporary password in memory only, without printing it in logs.

## 3. Pets

Use a timezone-aware reference instant T captured at fixture setup; all relative dates are calculated from T. Birth dates are past calendar dates, chosen to match the confirmed life-stage definitions.

| Alias | Owner | Name | Species | Sex | Life stage | Birth date | Microchip | Breed |
|---|---|---|---|---|---|---|---|---|
| A1 | A | QA Miso | Cat | Female | Adult (confirm enum) | T minus 3 years, Exact | No; no number | Omitted |
| A2 | A | QA Pati | Dog | Male | Adult (confirm enum) | T minus 4 years, Estimated | Yes; synthetic valid-format number CHIP_A2 | Omitted |
| B1 | B | QA Luna | Cat | Female | Adult (confirm enum) | T minus 2 years, Exact | No; no number | Omitted |

Use backend-generated Pet IDs. A2 can serve as the empty clinical-history control; B1 provides a second-owner positive control. For the manually specified Other species case, use a separate temporary pet with a species/life-stage combination agreed with the developers. Do not assume an enum or microchip length not confirmed by the implementation.

## 4. Health diary

| Alias | Pet | Creator | Observation time | Symptoms / notes |
|---|---|---|---|---|
| D_A1 | A1 | A | T minus 2 hours | One confirmed SRS symptom; note: QA observation A1 |
| D_A2 | A1 | A | Same local calendar day as D_A1 | No symptom; non-empty note: QA note only |
| D_B1 | B1 | B | T minus 1 day | Non-empty note: QA observation B1 |

For same-day cases, choose two distinct past times on a fixed test calendar day if T is near midnight. Creation time is recorded separately by the backend. Use actual supported symptom values; never infer them from the example aliases. Create an additional Normal / No Concerns-only case where supported; do not mix with symptoms except in the explicit invalid-input case.

## 5. Clinical records

| Alias | Pet | Creator | Visit date | Visit type | Optional fields |
|---|---|---|---|---|---|
| C_A_OLD | A1 | VET | T date minus 10 days | Valid confirmed visit type | Synthetic note only |
| C_A_NEW | A1 | VET | T date minus 2 days | Valid confirmed visit type | Reason, findings and notes populated with synthetic text |
| C_A_SAME | A1 | VET | Same date as C_A_NEW | Valid confirmed visit type | Diagnosis/treatment/medication omitted |
| C_B1 | B1 | VET | T date minus 3 days | Valid confirmed visit type | Synthetic note only |

Use backend-generated record IDs. A2 has no clinical records. For newest-first verification use different visit dates; same-day tie-break behavior is not assumed and requires agreement if relevant. No actual medical claims or real health records are used.

## 6. Invalid-input variations (create separately from baseline)

| Variant | Mutation | Expected behavior |
|---|---|---|
| I01 | Owner full name missing/blank | Creation denied; no account saved |
| I02 | Phone missing or confirmed-invalid format | Creation denied |
| I03 | Password confirmation mismatch or disallowed password | Change denied; pending gate remains |
| I04 | Pet references nonexistent owner | Creation denied |
| I05 | Required pet identity field missing (one per test) | Creation denied |
| I06 | Other species without manually supplied value | Creation denied |
| I07 | Microchip Yes without number | Creation denied |
| I08 | Observation has no symptoms and blank note | Creation denied |
| I09 | Observation time later than T | Creation denied |
| I10 | Normal / No Concerns plus a confirmed symptom | Creation denied |
| I11 | Clinical visit date or visit type missing (one per test) | Creation denied |
| I12 | Foreign owner/pet/diary/clinical identifier | Forbidden access; no data leakage or mutation |

## 7. Implementation hand-off

- Map aliases to actual Django models, factories, URL names and serializer fields after backend delivery.
- Seed related objects in dependency order: accounts → pets → diary/clinical records. Use separate database states for account creation, password change and other mutation tests.
- Test both owner A and owner B positive controls before cross-owner denial; check list and detail responses and database state.
- Reset or isolate the database per test using the project's Django test runner. Never run these fixtures on production data.
- Record actual factory/test names and commit SHA in the final verification evidence. No executable fixtures or test results are claimed yet.
