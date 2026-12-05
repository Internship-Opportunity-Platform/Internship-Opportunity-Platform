# Internship Opportunity Platform

## Project Overview
The Internship Opportunity Platform is a web-based system designed to connect university students with companies offering internship opportunities.

The platform aims to simplify the process of publishing internship opportunities, submitting applications, and tracking application statuses.

## Main Users
- **Students:** Browse internship opportunities and submit applications.
- **Company Representatives:** Publish internship opportunities.
- **Training Office Administrators:** Review opportunities and manage student applications.

## Main Features
- Browse available internship opportunities.
- View internship opportunity details.
- Submit internship applications.
- Track application statuses.
- Review and manage internship opportunities.

## Technologies
- Backend: Python (Flask), served by Gunicorn.
- Frontend: HTML templates (Jinja2).
- Database: SQLite (stored in a Docker volume).
- Deployment: Docker and Docker Compose.

## Run with Docker
Requirements: Docker Desktop (or Docker Engine with Compose).

```bash
git clone https://github.com/Internship-Opportunity-Platform/Internship-Opportunity-Platform.git
cd Internship-Opportunity-Platform
docker compose up -d --build
```

Open http://localhost:8000 in the browser.

| Command | What it does |
|---|---|
| `docker compose ps` | Show the running container |
| `docker compose logs -f` | Show the app logs |
| `docker compose restart` | Restart the container (data stays) |
| `docker compose down` | Stop and remove the container (data stays in the volume) |
| `docker compose down -v` | Remove the container **and** delete all data |

Only fake test data is used (e.g. Test Student 1). No real student data.

## Project Management
The project uses Jira and the Scrum methodology to organize and track development tasks.

## Admin Module (Member 3)

Includes dashboard, student activation/search, company records, application status management, and CSV reports. See [Admin module analysis and acceptance criteria](docs/admin-module.md).

Set `ADMIN_EMAIL`, `ADMIN_PASSWORD`, and a random `SECRET_KEY` in your environment (or an untracked `.env` for Compose), then rebuild with `docker compose up -d --build`. Visit `/admin/login`. No administrator credentials are enabled by default. Local run: install requirements, export the same variables, then run `python app/app.py`.

Only synthetic data should be used. Company management covers records and activation; representative login is outside this module.


### Administrator login with Docker

Before starting Docker Compose, copy the example configuration:

```bash
cp .env.example .env
```

Edit `.env` next to `compose.yaml` and replace the example values:

```dotenv
ADMIN_EMAIL=admin@example.test
ADMIN_PASSWORD=Replace-With-A-Strong-Demo-Password
SECRET_KEY=Replace-With-A-Long-Random-Secret
```

Use a strong demonstration password. Generate a random secret with `openssl rand -hex 32` and use the result for `SECRET_KEY`. Keep `.env` local; it is excluded from Git and the Docker build context.

Start Docker Desktop, then run:

```bash
docker compose up -d --build
docker compose ps
```

Open http://localhost:8000/admin/login and sign in using the `ADMIN_EMAIL` and `ADMIN_PASSWORD` values from `.env`. This Docker configuration uses port 8000, independently of a local Flask process on port 5001. Administrator access stays disabled when the credentials are not configured.

The database and uploaded files are created locally in the Docker volume. Do not commit `app/data/`, `.env`, or `__pycache__/` directories. To stop the application while keeping its data, run `docker compose down`.
