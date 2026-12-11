# Sprint 3 P0 API handoff — Efe, 11 December 2026

Baseline: upstream develop d01664af04bf224cb79e6c63434122e5ba966c42, OpenAPI 0.7.0-sprint3-draft.1.
This is an implementation candidate, not evidence of successful runtime tests or completed user stories.

Base: /api/v1, no trailing slash. Use Authorization: Bearer <access_token>. Login and password change are provided by the existing accounts app. Password change invalidates the token; log in again. All new protected routes use the existing password-change gate, role permissions and object isolation.

| Method and route | Role | Response |
|---|---|---|
| GET /species | both | array of code/display_name/supports_predefined_vaccines |
| GET /symptoms | both | array of category/code/display_name |
| GET /pets | both | items/next_cursor; owner sees own pets |
| GET /pet-owners/{ownerId}/pets | vet | items/next_cursor |
| POST /pet-owners/{ownerId}/pets | vet | 201 Pet |
| GET /pets/{petId} | both | Pet |
| GET /pets/{petId}/observations | both | items/next_cursor, newest observed time first |
| POST /pets/{petId}/observations | owner | 201 Observation |
| GET /pets/{petId}/medical-records | both | items/next_cursor, newest visit date first, no deleted records |

Example pet request: {"name":"Luna","species_code":"CAT","sex":"FEMALE","date_of_birth":"2024-01-01","birth_date_accuracy":"ESTIMATED","life_stage":"YOUNG_ADULT","microchip_status":"NO"}.
Use CAT: KITTEN/YOUNG_ADULT/MATURE_ADULT/SENIOR; DOG: PUPPY/YOUNG_ADULT/MATURE_ADULT/SENIOR; OTHER: JUVENILE/YOUNG_ADULT/ADULT/SENIOR. OTHER requires other_species_name. YES requires microchip_number; NO omits it. Breed optional.
Example diary request: {"observations":[{"category":"DIGESTIVE","symptom_code":"DIARRHEA"}],"notes":"Synthetic observation"}.
Use GET /symptoms as the catalogue. The _OTHER codes require custom_description. Omitted observed_at defaults to server time; use ISO 8601 with offset. Normal / No Concerns alone is accepted per OpenAPI (confirm against MVP wording with Product Owner); no symptoms may accompany it. Life-stage API code normalization and symptom catalogue codes are proposed implementation conventions; confirm with frontend and Product Owner.

List responses use limit/cursor (default 20, max 100), opaque next_cursor, and empty items with null cursor. GET /pets supports include_archived and clinical_status; observations support from_date/to_date in clinic time zone. IDs are generated UUID strings. 401 unauthenticated, 403 wrong role/password change required, 404 inaccessible or missing pet, 422 validation; use existing application/problem+json handler.

US-07 dependency: use pets.models.MedicalRecord for the veterinarian create endpoint; do not create a second clinical table. It stores veterinarian/pet references, visit_date/type, optional clinical fields and deleted_at. Vet write is assigned to Hüseyin and is not implemented here; the read endpoint works once records exist. The tests seed records directly. Coordinate integration with US-07 before claiming the demo is ready.

Not implemented here: pet edit/archive/photos/personal details, observation edit/delete/statistics, medical record create/edit/delete/restore, vaccinations or other P1/P2 features. Owner must not modify clinical data; current protected list routes deny owner POST. Unimplemented routes are not working endpoints.

Run from repository root after checking requirements and creating a virtual environment:
```sh
python -m pip install -r requirements.txt
python manage.py makemigrations --check --dry-run
python manage.py migrate
python manage.py check
python manage.py test
python manage.py runserver
```
CI, migrations, MySQL, actual token-based integration and frontend browser/CORS behavior must be verified. Frontend currently has some calls to deferred routes: keep those controls disabled or explicitly handle unavailable features. Same-origin /api/v1 avoids cross-origin issues; if separate frontend server is used, agree on a restricted development proxy/CORS policy rather than enabling unrestricted access.

No existing account implementation, OpenAPI or frontend files were changed. No full SRS story is claimed Done.
