# Pawthy – Sprint 3 Scrum Master Report

**Course:** BM321 – Software Engineering  
**Team:** Team 10  
**Scrum Master:** İclal Yılmazoğlu  
**Submission Date:** 14 December 2026

## 1. Sprint Goal

The main goal of Sprint 3 was to deliver the first working MVP of Pawthy, implement the prioritized user stories, integrate the frontend and backend, and establish a CI pipeline using GitHub Actions. The sprint also aimed to meet the minimum 50% unit test coverage requirement.

## 2. Sprint Planning and Task Distribution

At the beginning of the sprint, the Product Owner determined the MVP scope and prioritized the user stories. Based on these priorities, the Technical Lead prepared the technical task distribution and implementation order.

Sıla was responsible for testing and coverage planning, while Hüseyin Arda was responsible for the CI pipeline alongside his backend contributions. Sudenaz and Aybüke worked on frontend development and integration.

As Scrum Master, I coordinated the process, communicated deadlines, followed up on assigned tasks and monitored the team's progress.

Two progress reviews were scheduled for 6 and 12 December to track development before the submission deadline.

## 3. Meetings and Communication

### 6 December – Intermediate Progress Review

**Attendance:** All seven team members.

- Reviewed the assigned tasks and individual progress.
- Checked the tasks expected to be completed by the first review date.
- Discussed remaining work and implementation dependencies.
- Reviewed expectations for the next progress review.

### 12 December – Pre-submission Progress Review

**Attendance:** All seven team members.

- Reviewed progress against the agreed deadlines.
- Checked the status of assigned responsibilities.
- Discussed remaining development and integration work.
- Reviewed the tasks that needed to be completed before submission.

Throughout the sprint, the team maintained regular communication, shared progress updates, exchanged feedback and discussed implementation decisions. I followed up on assigned tasks and monitored progress between the scheduled meetings.

## 4. Sprint Progress

| Date | Activity |
| --- | --- |
| 2–3 December | MVP scope definition and technical task distribution |
| 6 December | First progress review, initial development, CI setup and test planning |
| 7–11 December | Continued development and progress tracking |
| 12 December | Second progress review and remaining task follow-up |
| 13 December | Frontend and backend integration, testing and Product Owner review |
| 14 December | Documentation and submission preparation |

The main implementation focused on the following P0 user stories:

- US-01 – Create Pet Owner Accounts
- US-02 – First Login and Password Management
- US-03 – Role-Based Access Control
- US-04 – Manage Pet Profiles
- US-05 – Record Health Observations
- US-07 – Manage Clinical Records
- US-08 – View Clinical Records

The team also implemented additional functionality related to vaccination records, reminders, clinic availability, appointment management and clinical record editing.

On 13 December, the Product Owner reviewed the core MVP functionality through a manual walkthrough. The main user flows were demonstrated successfully, while final acceptance remained subject to further verification.

## 5. Challenges and Solutions

### P1 Task Distribution

During the sprint, we identified that some P1 backend tasks were not explicitly included in the initial technical task distribution.

Hüseyin Arda and Mehmet Efe took on additional development responsibilities to address this issue. Hüseyin contributed to US-07, US-09, US-10 and US-11, while Efe worked on P0 and P1 backend development, scheduling and frontend API integration.

The team addressed the situation through communication and collaboration.

### Time Management and Integration

Some development and integration tasks were completed close to the submission deadline. Regular progress checks and communication helped the team coordinate the remaining work.

For future sprints, starting integration and testing earlier would allow more time to identify and resolve potential issues.

## 6. Testing and Continuous Integration

According to the recorded CI results and the Product Owner's review:

| Item | Result |
| --- | --- |
| GitHub Actions CI | Successful |
| Automated tests | 105 passed |
| Total statement coverage | 95% |
| Minimum coverage threshold | 50% |
| CI execution date | 13 December 2026 |

The recorded CI run successfully passed the configured coverage threshold. The 95% result represents total statement coverage across the automated test suite. Separate unit test coverage and final QA documentation remain subject to QA confirmation.

[CI Run #35](https://github.com/HUARGE/Pawthy/actions/runs/49120912289)

## 7. Scrum Master Contributions

During Sprint 3, my main responsibilities were:

- Coordinating sprint activities and team communication.
- Communicating deadlines and review dates.
- Organizing the 6 and 12 December progress reviews.
- Following up on assigned tasks and individual progress.
- Supporting coordination between team members.
- Tracking remaining tasks and submission requirements.
- Preparing the Sprint 3 report, team contributions document and submission checklist.

## 8. Sprint Retrospective

### What Went Well

- All team members attended both progress reviews.
- Regular communication was maintained throughout the sprint.
- Team members supported each other when additional responsibilities were needed.
- The core MVP functionality was demonstrated.
- The CI pipeline successfully executed the automated tests.

### Areas for Improvement

- Define responsibilities for all selected priorities more clearly.
- Start frontend and backend integration earlier.
- Update testing documentation alongside development.
- Allow more time for final testing and submission preparation.

### Next Steps

For Sprint 4, the team should continue regular progress reviews, improve task distribution, follow up on remaining functionality and coordinate the final integration and testing activities.

## 9. Conclusion

During Sprint 3, the team progressed from planning and design to a working MVP. Despite some challenges in task distribution and integration, regular communication and collaboration helped the team continue development.

Final technical verification, Product Owner acceptance and release publication remain subject to the review of the responsible team members.

## 10. References

- [Pawthy Repository](https://github.com/HUARGE/Pawthy)
- [Sprint 3 Task Allocation](https://github.com/HUARGE/Pawthy/blob/develop/docs/sprint-reports/sprint3-mvp-task-allocation.md)
- [Pull Requests](https://github.com/HUARGE/Pawthy/pulls)
- [Issues](https://github.com/HUARGE/Pawthy/issues)
- [CI Run #35](https://github.com/HUARGE/Pawthy/actions/runs/49120912289)
