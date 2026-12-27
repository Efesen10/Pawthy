# Pawthy – Sprint 4 Scrum Master Report

**Course:** BM321 – Software Engineering  
**Team:** Team 10  
**Scrum Master:** İclal Yılmazoğlu  
**Sprint period:** 15–27 December 2026  
**Submission deadline:** 27 December 2026

## 1. Sprint Goal

The goal of Sprint 4 was to improve the MVP delivered in Sprint 3 and prepare Pawthy for the final project delivery. The main priorities were completing the owner and veterinarian workflows, addressing the remaining issues, improving the user experience, and preparing the automated tests, Docker setup, SonarQube reports and architecture documentation required for the final submission.

## 2. Sprint Planning and Coordination

The sprint was divided into two weeks. The first week focused on the remaining functionality and improvements from Sprint 3. The second week focused on acceptance findings, final integration, regression testing and submission preparation.

| Period | Main focus |
| --- | --- |
| 15–20 December | Review of remaining requirements, backend and frontend improvements, integration and E2E tests, Docker and SonarQube setup |
| 21–27 December | Acceptance-related corrections, remaining API integrations, final QA, technical documentation and release preparation |

The Product Owner defined the final product scope and acceptance criteria. The Technical Lead coordinated technical dependencies and backend implementation. Frontend, QA and DevOps work was distributed according to the team members' responsibilities. As Scrum Master, I communicated the two-week task plan and followed up on the overall progress and final delivery requirements.

## 3. Progress Reviews

The initial checkpoint was planned for 20 December, with the second week reserved for the remaining work and final preparation.

The Product Owner carried out product reviews on 20 and 22 December. The review identified areas requiring further work, particularly owner reminders, appointments, clinic availability, session behavior and UI consistency. These findings were recorded in [issue #82](https://github.com/HUARGE/Pawthy/issues/82) and used as a reference for the following implementation and testing activities.

During the second week, the team continued working on the reported findings through GitHub issues and pull requests. Backend and frontend integration changes were merged between 23 and 25 December, followed by additional QA and regression testing on 26 and 27 December.

## 4. Development Progress

- Owner portal: health diary, analytics, vaccination reminders, appointments, personal notes, photo management, pet archive and restoration, guided tour and account preferences.
- Veterinarian portal: owner-first navigation, pet-specific records, clinical record restoration, clinical status management, scheduling, responsive layouts and theme consistency.
- Backend: calendar and appointment validation, observation statistics, profile preferences, pet lifecycle operations, notifications, authentication and updated API documentation.
- DevOps: Docker Compose configuration, running instructions, SonarQube analysis, technical debt documentation and release preparation.
- QA: integration, end-to-end and regression tests covering owner and veterinarian workflows, authentication, data isolation, observations, reminders and appointments.

## 5. Testing and Release Preparation

| Area | Recorded evidence |
| --- | --- |
| Docker | One-command startup documented and verified by DevOps in [PR #85](https://github.com/HUARGE/Pawthy/pull/85). |
| Automated testing | The 27 December follow-up in [PR #95](https://github.com/HUARGE/Pawthy/pull/95) reports 245 Django, 31 Playwright and 4 JavaScript calendar tests passing locally (280/280). |
| Coverage and CI | 96% Python statement coverage reported in the QA follow-up; [CI run](https://github.com/HUARGE/Pawthy/actions/runs/52011402155). |
| SonarQube | Quality Gate passed, 0 new issues and 66 remaining medium reliability issues documented in [PR #87](https://github.com/HUARGE/Pawthy/pull/87) and [PR #88](https://github.com/HUARGE/Pawthy/pull/88). |
| Architecture | Updated architecture diagrams, OpenAPI documentation and defense preparation included in [PR #90](https://github.com/HUARGE/Pawthy/pull/90). |
| Release | [v0.4.1](https://github.com/HUARGE/Pawthy/releases/tag/v0.4.1) – Sprint 4 final, published on 27 December after the QA fixes and [release PR #96](https://github.com/HUARGE/Pawthy/pull/96). |

The recorded test and analysis results apply to the revisions on which they were obtained. The final QA PR #95 was merged on 27 December. Product Owner acceptance is tracked separately in issue #82.

## 6. Scrum Master Contributions

- Divided the final sprint into two weeks and communicated the planned responsibilities and deadlines.
- Coordinated the final sprint task distribution according to the team roles.
- Followed up on the progress of the remaining development, integration, testing and documentation work.
- Supported coordination between the Product Owner, Technical Lead, frontend developers, QA and DevOps.
- Prepared the Scrum Master report, team contribution summary and final submission checklist.
- Consolidated the available repository evidence for final delivery.

## 7. Retrospective

The team progressed from the initial MVP to a more complete application with additional functionality, improved usability and stronger automated testing. The acceptance review helped identify integration and usability issues before the final delivery.

A useful improvement for future projects would be to verify cross-portal integration earlier and keep acceptance, testing and release evidence aligned with the same revision. This would reduce the amount of coordination required near the deadline.

## 8. References

- [Pawthy repository](https://github.com/HUARGE/Pawthy)
- [Issues](https://github.com/HUARGE/Pawthy/issues)
- [Pull requests](https://github.com/HUARGE/Pawthy/pulls)
- [GitHub Actions](https://github.com/HUARGE/Pawthy/actions)
- [Product Owner acceptance review – PR #83](https://github.com/HUARGE/Pawthy/pull/83)
- [Final QA and regression report – PR #95](https://github.com/HUARGE/Pawthy/pull/95)
- [Release history](https://github.com/HUARGE/Pawthy/releases)
