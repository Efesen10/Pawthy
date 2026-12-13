# Sprint 3 P1 scheduling handoff — 13 December 2026

Base: upstream develop 0927a9250a87fea772bc7acced2d1174139586e5. This proposal adds the missing US-11/12 scheduling backend to the existing clinic app; it does not replace the US-09/10 vaccination or clinic contact code. Review and CI required.

## Routes (prefix /api/v1; no trailing slash)
| Route | Methods | Role |
|---|---|---|
| /veterinarian/schedule | GET, PUT | veterinarian |
| /availability/calendar | GET | public |
| /availability/blocks | GET, POST | veterinarian |
| /availability/blocks/{blockId} | PATCH, DELETE | veterinarian |
| /busy-times | GET, POST | veterinarian |
| /busy-times/{busyTimeId} | PATCH, DELETE | veterinarian |
| /veterinarian/calendar | GET | veterinarian |
| /appointments | GET, POST | vet writes; owner reads own |
| /appointments/{appointmentId} | GET, PATCH | vet writes; owner reads own |

Weekly schedule example: {"timezone":"Europe/Istanbul","periods":[{"day_of_week":1,"start_time":"09:00","end_time":"17:00"}]}. Empty schedule means closed, not an assumed opening time.

Availability block example: {"starts_at":"2026-12-14T10:00:00+03:00","ends_at":"2026-12-14T11:00:00+03:00","status":"BUSY","note":"private"}. Public calendar GET ?view=day&from=2026-12-14T00:00:00%2B03:00&to=2026-12-15T00:00:00%2B03:00. Public intervals expose status and times only; clinic_phone_number is public. Vet calendar GET ?view=week&date=2026-12-14. Bounds use half-open intervals.

Appointment input: {"owner_id":"<existing owner ID>","starts_at":"2026-12-14T09:00:00+03:00","ends_at":"2026-12-14T09:30:00+03:00","pets":[{"pet_id":"<existing pet UUID>","visit_type":"ROUTINE_CHECKUP"}]}. Vet only; active pets must belong to selected owner, duration >=10 minutes, no duplicate pet, no overlaps or unavailable intervals. Cancellation PATCH {"status":"CANCELLED"} retains history and frees time. Owner response omits appointment-level private notes/owner name; public calendar never includes appointment data. GET list returns items/next_cursor sorted earliest first. Offset timestamps required. 401/403/404/422/409 follow existing problem format. Weekly/blocks changes preserve existing appointments.

Implementation conventions needing review: no automatic slots, empty schedule closed; maximum public query and appointment span seven days; explicit overlapping blocks rejected; legacy BUSY overrides available; optional visit_type omitted if not supplied (OpenAPI AppointmentPetInput permits omission but output schema currently lists it required; PO/API review required). A seeded singleton schedule row serializes mutations on MySQL; concurrency on SQLite and MySQL runtime need separate verification. No UI changes in this scheduling commit; vet/owner UI integration and browser demo remain required.

Verification: migration, Django check, automated suite, coverage, browser E2E and MySQL must be verified on this revision. Existing upstream CI 97 tests/97% does not prove this revision.


## Frontend integration follow-up

The existing owner, public and vet screens are wired to the API, including P0 symptom category and medical-record field fixes, vaccination listing/create/edit, reminders list/filter, weekly hours/contact, calendar display/block create/remove and appointment list/create/edit/cancel. The UI uses the existing routes and authentication. Owner personal notes/photos/archive controls are disabled because their endpoints are deferred. The public calendar sends offset-aware exclusive range bounds. Vaccine catalogue is deliberately minimal (the OpenAPI example Rabies vaccine for CAT/DOG, manual names otherwise); PO/vet approval is required before expanding it. The weekly form supports one period per day and refuses to overwrite a multi-period schedule. Direct reminder-followup workflow, advanced block editing, multi-day appointment editing, full SRS and browser tests remain outside this basic UI slice. Existing backend/CI results do not verify these JavaScript changes.


## Final integration refinements

The frontend explicitly fetches each reminder status (the backend's default hides completed/discontinued and distant upcoming reminders) and supports recording a follow-up linked to the selected previous vaccination. A vaccination edit does not send an unchanged due date, preventing accidental reminder reactivation. Vet calendar supports single-day block edits/removal and manual appointment selection from the time grid. Clinical record edit is connected to the existing PATCH endpoint; old false "not available" message removed. The OpenAPI response schema now matches optional visit_type in the appointment input (review with PO). Added one catalogue and one scheduling pagination/optional-category API test. Runtime CI/browser validation is still required.
