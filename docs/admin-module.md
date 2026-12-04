# Task 3: Admin Module — Member 3

## Problem Analysis
The client is the University Training Office. Internship opportunities and student applications are currently managed through email, WhatsApp, and spreadsheets. This makes it difficult to track opportunities, link applications to students, and determine application statuses. The office needs a central place to view records, monitor applications, and manage participating users and companies.

## Primary User
The primary user is the Training Office Administrator. Other platform users are students and company representatives; the Admin Module works with their records. A company representative portal is outside this task.

## Product Goal
Centralize internship opportunities and student application tracking, allowing the administrator to understand platform activity and update application statuses without consulting multiple communication channels.

## MVP Scope

- Separate administrator login.
- Dashboard showing student, company, opportunity, and application counts, plus application status totals.
- Student search, profile viewing, and account activation or deactivation.
- Company listing, company creation with a contact email, and activation or deactivation.
- Application listing, filtering by status, and status updates.
- Reports by company showing opportunity counts, application counts, and status totals, with CSV download.

Outside this release: payments, real student data, email or WhatsApp notifications, administrator self-registration, multiple permission levels, an audit log, and production deployment. The priority is a small, usable first release.

## User Stories and Acceptance Criteria

### Administrator Login
As a Training Office Administrator, I want to log in to the Admin Module so that its management functions are protected.

- Valid credentials redirect the administrator to the dashboard.
- Invalid credentials display an error and do not grant administrator access.
- Visitors and students cannot access administrator pages or modify administrator-managed records.
- There is no default administrator password; access is enabled by configuring `ADMIN_EMAIL` and `ADMIN_PASSWORD`.
- Administrator actions that modify records require a valid CSRF token.

### Admin Dashboard
As an administrator, I want a summary of record counts and application statuses so that I can understand platform activity.

- Counts match the database and include inactive records.
- Application totals are grouped into Pending, Accepted, and Rejected.
- A clear empty state appears when there are no applications.

### Manage Students
As an administrator, I want to search for students and deactivate or reactivate their accounts so that I can manage access.

- Students can be searched by name or email, with university and major displayed.
- Deactivation prevents login and blocks an existing student session on its next protected request.
- Reactivation allows the student to log in again.
- Existing applications remain available, and student records are not deleted.

### Manage Companies
As an administrator, I want to add companies and manage their activation so that I can organize participating companies.

- Adding a company requires a name and contact email; duplicate company names are rejected.
- Companies already referenced by opportunities are added to the company table during database initialization.
- Opportunities belonging to inactive companies are hidden from the available opportunities list and cannot receive new applications.
- Existing opportunities and applications remain stored and appear in reports.
- Adding a company creates a company record, not a company representative login account.

### Monitor Applications
As an administrator, I want to view applications and update their statuses so that students can see their application outcomes.

- Each application displays the student name, opportunity, company, application date, and status.
- Applications can be filtered by status.
- Only Pending, Accepted, and Rejected are accepted as statuses; other values are rejected.
- After saving, the updated status appears on the student's My Applications page.

### Reports
As an administrator, I want a report grouped by company so that I can monitor internship activity.

- The report shows opportunity counts, application counts, and totals for each application status.
- Companies without opportunities or applications appear with zero counts.
- Multiple applications for one opportunity do not inflate the opportunity count.
- CSV download requires administrator access and matches the report data.

## Release Assumptions
Deactivation is reversible and is used instead of deletion. The administrator can change an application between any of the three statuses without a required sequence. Reports include all time periods. All demonstration and test data is synthetic. These are implementation decisions to review with the client, rather than confirmed client requirements.

## Open Questions for the Client

1. Must the administrator approve companies and opportunities before publication? Who makes the final decision to accept a student?
2. Are multiple administrators with different roles and permissions needed?
3. Should rejection or deactivation require a reason, and should changes be recorded in an audit log?
4. Which reporting periods and academic majors are needed? Is CSV sufficient?
5. Does the administrator need access to uploaded CVs, and what is the retention policy?
6. Does managing students and companies include editing all details or deleting records?

## Initial Risks

- Using real student data would violate the project constraint; only synthetic data is used.
- Incorrect administrator authorization could allow unauthorized changes to student records; access controls must be verified before delivery.
- Status changes without an audit log make decision reviews difficult; the audit log is deferred beyond the first release.
- Deactivating a company affects its opportunities; the interface explains the effect while preserving historical records.
- Different status definitions across team members could cause integration issues; this module uses the same three statuses as the Student Module.

## Implementation and Setup
The existing Flask and SQLite project was extended without introducing a new technology stack. The application interface and this document are in English.

Configure the following environment variables:

- `SECRET_KEY`: a long, random secret value.
- `ADMIN_EMAIL`: a demonstration administrator email address.
- `ADMIN_PASSWORD`: a strong demonstration administrator password.

These can be supplied through the runtime environment or a local, untracked `.env` file for Docker Compose. Run `docker compose up -d --build`, then open `http://localhost:8000/admin/login`.

For local execution, install `requirements.txt`, set the environment variables, run `python app/app.py`, and open `http://localhost:5000/admin/login`.

If port 5000 is already in use, run `python -m flask --app app/app.py run --port 5001` and open `http://localhost:5001/admin/login`.

Administrator access remains disabled until administrator credentials are configured. Existing databases are updated by adding the student activation field and company table without deleting records.

## Verification
Integration tests are available in `tests/test_admin.py`, using a temporary database and synthetic records. They cover administrator authorization and CSRF protection, application status updates and student visibility, student and company deactivation, reports, and migration of an existing database without losing the student record.

After installing the requirements, run:

```bash
python -m unittest discover -s tests -v
```

These tests do not include a visual browser inspection of the interface.
