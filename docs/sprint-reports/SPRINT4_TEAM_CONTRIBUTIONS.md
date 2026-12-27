# Pawthy – Sprint 4 Team Contributions

**Course:** BM321 – Software Engineering  
**Team:** Team 10  
**Prepared by:** İclal Yılmazoğlu – Scrum Master  
**Submission deadline:** 27 December 2026

## 1. Individual Contributions

### İclal Yılmazoğlu – Scrum Master

- Prepared the two-week sprint plan and communicated the task distribution and deadlines.
- Followed up on team progress and supported coordination between the different work areas.
- Consolidated the final delivery requirements and prepared the Scrum Master report, team contribution summary and submission checklist.

### Deniz Alagöz – Product Owner / Requirements Engineer

- Defined the final product scope, priorities and acceptance criteria.
- Documented remaining product requirements, usability issues and expected behavior.
- Conducted acceptance reviews on 20 and 22 December and recorded the results and follow-up requirements.
- Prepared the requirements verification report covering US-01–US-14 and S4-01–S4-16.

**Evidence:** [Issue #82](https://github.com/HUARGE/Pawthy/issues/82), [PR #83](https://github.com/HUARGE/Pawthy/pull/83).

### Mehmet Efe Şen – Lead Software Architect / Technical Lead

- Coordinated technical implementation and backend integration.
- Improved appointment interval validation, calendar integrity and authorized observation statistics.
- Implemented backend support for profile preferences, personal notes, photos, pet archiving, clinical record restoration and lifecycle auditing.
- Improved authentication, session management, appointment notifications and vaccination reminder acknowledgments.
- Added regression tests and database migrations, updated OpenAPI documentation and architecture diagrams, and prepared architecture defense material.

**Evidence:** [PR #77](https://github.com/HUARGE/Pawthy/pull/77), [PR #78](https://github.com/HUARGE/Pawthy/pull/78), [PR #90](https://github.com/HUARGE/Pawthy/pull/90).

### Hüseyin Arda Gençağa – DevOps / Implementation

- Configured Docker Compose for the application and MySQL database.
- Set up SonarQube analysis and documented the application startup instructions.
- Addressed 15 new-code issues reported by SonarQube and prepared the technical debt report.
- Coordinated the CI and release preparation, including the v0.4.0 and v0.4.1 Sprint 4 releases.

**Evidence:** [PR #71](https://github.com/HUARGE/Pawthy/pull/71), [PR #85](https://github.com/HUARGE/Pawthy/pull/85), [PR #86](https://github.com/HUARGE/Pawthy/pull/86), [PR #87](https://github.com/HUARGE/Pawthy/pull/87), [PR #88](https://github.com/HUARGE/Pawthy/pull/88), [PR #96](https://github.com/HUARGE/Pawthy/pull/96).

### Sıla Gevrek – QA / Test Automation

- Developed automated integration, end-to-end and regression tests.
- Tested both user roles, data isolation, authentication, observations, appointments and vaccination reminders.
- Added an isolated E2E test runner and final QA documentation, including a regression matrix and test results.
- Addressed sign-out and additional usability issues found during QA and performed supplementary browser checks.
- Reported 280 passing local test executions in the 27 December follow-up and 96% Python statement coverage in CI.

**Evidence:** [PR #74](https://github.com/HUARGE/Pawthy/pull/74), [PR #95](https://github.com/HUARGE/Pawthy/pull/95), [CI results](https://github.com/HUARGE/Pawthy/actions/runs/52011402155). PR #95 was merged on 27 December.

### Sudenaz Balcı – Frontend Development / Owner Portal

- Improved the Daily Health Log, draft handling, diary history, health analytics and guided tour.
- Integrated vaccination reminders, reminder history, appointments and clinic availability.
- Improved the owner dashboard, responsive design, dark mode, validation and session handling.
- Integrated personal notes, care preferences, photos, pet archive and restoration, account-based theme preferences, notification acknowledgment and tutorial persistence.
- Performed manual checks of the owner portal and its API integrations.

**Evidence:** [PR #80](https://github.com/HUARGE/Pawthy/pull/80), [PR #89](https://github.com/HUARGE/Pawthy/pull/89), [PR #93](https://github.com/HUARGE/Pawthy/pull/93).

### Aybüke Nur Altınışık – Frontend Development / Veterinarian Portal

- Implemented owner-first navigation and improved pet-specific clinical records, observations, vaccinations and reminders.
- Integrated calendar availability, scheduling validation and observation statistics into the veterinarian interface.
- Improved responsive layouts, date formatting, theme consistency, navigation, validation and user feedback.
- Integrated account-based theme persistence, clinical record restoration, clinical profile photos and pet clinical status management.
- Added four veterinarian E2E tests, updated an observation E2E test and completed final UI and authentication improvements.

**Evidence:** [PR #76](https://github.com/HUARGE/Pawthy/pull/76), [PR #79](https://github.com/HUARGE/Pawthy/pull/79), [PR #81](https://github.com/HUARGE/Pawthy/pull/81), [PR #84](https://github.com/HUARGE/Pawthy/pull/84), [PR #92](https://github.com/HUARGE/Pawthy/pull/92), [PR #94](https://github.com/HUARGE/Pawthy/pull/94).

## 2. Team Collaboration

The team worked across requirements, technical implementation, frontend development, QA and deployment preparation. The Product Owner's acceptance findings provided a shared reference for the second-week corrections. Changes were tracked through GitHub issues and pull requests, with testing and documentation carried out by the responsible contributors.

This summary records the main individual contributions and representative repository evidence. The full contribution history is available in the [Pawthy repository](https://github.com/HUARGE/Pawthy).
