# Pawthy – Sprint 4 Final Submission Checklist

**Course:** BM321 – Software Engineering  
**Team:** Team 10  
**Prepared by:** İclal Yılmazoğlu – Scrum Master  
**Submission deadline:** 27 December 2026, 23:59

Checked items indicate that the corresponding material or implementation evidence is available. Final integrated acceptance and submission are tracked separately.

## 1. Product and Documentation

- [x] Owner and veterinarian portal implementation and acceptance-related improvements recorded.
- [x] Product requirements and acceptance review documented.
- [x] Architecture diagrams and updated technical documentation prepared.
- [x] Team responsibilities and contributions documented.

## 2. Deployment, Testing and Code Quality

- [x] Docker Compose configuration and one-command startup instructions available.
- [x] Automated integration and E2E tests implemented and results documented.
- [x] Regression test results and CI evidence recorded.
- [x] SonarQube analysis and technical debt report prepared.

## 3. Final Delivery

- [x] Repository link and relevant issues, pull requests and technical evidence collected.
- [x] Final Sprint 4 release v0.4.1 published.
- [ ] Confirm final Product Owner acceptance and any remaining visual review.
- [ ] Confirm the live demonstration and architecture defense preparation, including each member's own contribution.
- [ ] Submit the final project materials through Microsoft Teams.

## 4. Submission Evidence

| Required material | Reference |
| --- | --- |
| Repository | [HUARGE/Pawthy](https://github.com/HUARGE/Pawthy) |
| Issues and pull requests | [Issues](https://github.com/HUARGE/Pawthy/issues) · [Pull requests](https://github.com/HUARGE/Pawthy/pulls) |
| Final Sprint 4 release | [v0.4.1](https://github.com/HUARGE/Pawthy/releases/tag/v0.4.1) · [PR #96](https://github.com/HUARGE/Pawthy/pull/96) |
| Docker configuration and instructions | [README](https://github.com/HUARGE/Pawthy/blob/develop/README.md) · [docker-compose.yml](https://github.com/HUARGE/Pawthy/blob/develop/docker-compose.yml) · [PR #85](https://github.com/HUARGE/Pawthy/pull/85) |
| Integration and E2E test reports | [PR #74](https://github.com/HUARGE/Pawthy/pull/74) · [Final QA PR #95](https://github.com/HUARGE/Pawthy/pull/95) |
| CI pipeline and results | [GitHub Actions](https://github.com/HUARGE/Pawthy/actions) · [QA CI run](https://github.com/HUARGE/Pawthy/actions/runs/52011402155) |
| SonarQube and technical debt | [Technical debt report](https://github.com/HUARGE/Pawthy/blob/develop/docs/technical-debt-report.md) · [PR #87](https://github.com/HUARGE/Pawthy/pull/87) |
| API and architecture documentation | [PR #90](https://github.com/HUARGE/Pawthy/pull/90) |
| Product Owner review | [PR #83](https://github.com/HUARGE/Pawthy/pull/83) · [Issue #82](https://github.com/HUARGE/Pawthy/issues/82) |
| Team information | Sprint 4 Team Contributions |
| Sprint coordination | Sprint 4 Scrum Master Report |

## 5. Running the Application

From the repository root, with Docker and Docker Compose available:

```bash
docker compose up --build -d
```

Local application entry point: <http://localhost:8000/frontend/vet-login.html>

The application is configured for local Docker-based demonstration. A separate public deployment link is included only if applicable.

**Final verification note:** The final QA PR #95 was merged on 27 December and its changes were included in release v0.4.1. Product Owner acceptance remains tracked in issue #82.
