# ADR-0001: Strict working-hours and appointment conflict validation

- **Status:** Product decision recorded; implementation prepared for independent review
- **Decision date:** 2026-12-17
- **Implementation review:** 2026-12-19
- **Decider:** Product Owner (Deniz Alagöz), Sprint 4 Final Scope and Acceptance Criteria, sections 2, 3 (AC-02.2/03/07), 9.
- **References:** [#64](https://github.com/HUARGE/Pawthy/issues/64), US-11/12, S4-02
- **Baseline:** `892a628a8901af694b85d258ff8f056ed0b12c02`

## Context

The Sprint 2 SRS-derived C4/UML documents describe a warning and explicit out-of-hours vet override. The PO's later decision explicitly excludes this. In the Sprint 3 code, an explicit AVAILABLE block can also open time outside the weekly schedule, despite the stated restriction. The hour-grid UI collapses different statuses into one cell; e.g. a valid 11:30 appointment is shown as AVAILABLE/BUSY for the whole hour.

## Decision and interpretation

- New or rescheduled confirmed appointments must fit actual clinic working hours, have a duration of at least ten minutes, belong to the selected owner and active pets, and must not overlap any BUSY block or other confirmed appointment. Reject unavailable/conflicting time with HTTP 409; no warning/acknowledge override.
- Interpret clinic working hours as the recurring schedule. AVAILABLE blocks can describe time inside it, not extend it or bridge its gaps. To extend working hours, the vet must explicitly amend the weekly schedule. Legacy out-of-hours AVAILABLE records are retained but do not open time. A newly created or changed AVAILABLE range outside recurring hours returns 409.
- Retain immutable existing appointment history and confirmed occupancy when a schedule/block is later changed; never automatically cancel, move or delete existing records. Cancellation releases the interval. Validate appointments and block mutations under the existing singleton schedule lock.
- Use offset-aware Europe/Istanbul half-open intervals [start, end). Public responses contain exactly the effective times and status, not appointment IDs, pets, owners or notes. Privileged event details remain separately available to vet.
- Do not invent a COMPLETED appointment transition or notification API. The SRS Scheduled/Completed/Canceled mapping and S4-10 notification/read-state are distinct required open work; see [as-built handoff](../architecture/sprint4-calendar-as-built.md).

This is a conservative interpretation of the PO's no-override decision; if one-off extensions of clinic working hours are intended, the PO/API owner must explicitly agree how to define them before enabling that behavior. Do not bypass the restriction by silently marking closed hours AVAILABLE.

## Alternatives considered

- Keep the historical SRS override — rejected by the 17 December product decision.
- Retain implicit out-of-hours AVAILABLE exceptions — rejected for this implementation because it would contradict the strict recurring-hours interpretation.
- Redesign the calendar API into generated slots — unnecessary; the existing exact interval API is sufficient.

## Consequences

Historical Sprint 2 architectural documents remain evidence of the then-current target and must not be read as the accepted Sprint 4 scheduling contract. This ADR supersedes their override-related statements for Sprint 4. The existing public and private paths, enum spellings, persisted records and role checks remain intact; the team still needs MySQL concurrency, browser, regression and independent PO/QA acceptance on the integrated commit.
