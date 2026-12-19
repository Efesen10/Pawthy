# Sprint 4 — Observation statistics API handoff

**Efe technical work · 19 December 2026 ·** [#66](https://github.com/HUARGE/Pawthy/issues/66), S4-04 AC-04.3–06, US-05/06.

Base: develop `892a628a8901af694b85d258ff8f056ed0b12c02`. The PO's final Sprint 4 scope approves the previously documented but unmounted operation. This is a backend/contract implementation only; frontend chart and usability acceptance remains with the frontend owners.

## Contract

`GET /api/v1/pets/{petId}/observation-statistics?from_date=2026-12-10&to_date=2026-12-12`

- Authorized veterinarian or owner of the selected pet. First-login password gate remains enforced. Writes forbidden; other owners' pet IDs return 404.
- Both dates required as YYYY-MM-DD, inclusive Europe/Istanbul calendar dates. Invalid/missing or reversed ranges return 400. Unrecorded days are not populated.
- Each distinct symptom code per local date contributes exactly one count. Repeated entries and repeated symptom selections cannot inflate counts. Different symptoms on the same date are counted independently. Each Other category is grouped by its actual code; no inference from custom free text.
- `symptom_frequency` is sorted by descending count then code. `symptom_timeline` is sorted by date/code. Each timeline point reports 1 for that symptom on that day. Empty results return empty arrays.
- `observed_days` includes explicit note-only, normal and symptomatic observations; `normal_days` includes only dates with an explicit Normal / No Concerns entry. A separate symptomatic entry can occur on the same day. No entry is unknown, not healthy. No percentages or diagnostic conclusions are calculated.
- Returned dates and arrays are recomputed from persisted observations; create/edit/delete and switching or changing filters require refetching this read-only endpoint. No new models or migrations.

Example response (synthetic):

```json
{
  "pet_id": "11111111-1111-4111-8111-111111111111",
  "from_date": "2026-12-10",
  "to_date": "2026-12-12",
  "symptom_frequency": [
    {"symptom_code": "VOMITING", "display_name": "Vomiting", "count": 1}
  ],
  "symptom_timeline": [
    {"date": "2026-12-10", "symptom_code": "VOMITING", "display_name": "Vomiting", "reported_count": 1}
  ],
  "observed_days": ["2026-12-10", "2026-12-11"],
  "normal_days": ["2026-12-11"]
}
```

## Frontend integration guidance

Reuse selected pet context, date filters and existing API helper. Render actual values, not mock data. Label chart "Distinct days with reported symptom" and display empty/insufficient data state; if a percentage is later requested, define and label its denominator with the PO. Do not mark dates missing from observed_days as normal. Do not conflate observed days with symptom days or count one normal entry as evidence of a symptom-free calendar day. Retain owner CRUD and veterinarian read-only behavior. No UI files changed on this branch to avoid overwriting the current frontend work.

## Verification

`python manage.py test pets.test_observation_statistics`: 4 local SQLite API tests passed 19 December; deduplication, clinic-day boundaries, inclusive filters, explicit normal/note-only/missing dates, role/object isolation, read-only permissions and refresh after create/edit/delete. API and mounted route checked; independent frontend, MySQL/CI and PO/QA acceptance pending. This branch does not close #66 by itself.
