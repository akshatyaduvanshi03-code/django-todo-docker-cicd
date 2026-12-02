# Django To-Do App — Docker, Docker Compose & GitHub Actions CI/CD (PBL Assignment)

**Student:** AKSHAT ADITYA SINGH · **SAP ID:** 590018789

A containerized **Django To-Do CRUD application** (sourced from `Lab/Experiment-15/django_todo_app` in the main [backend](https://github.com/akshatyaduvanshi03-code/backend) repository) with:

- `Dockerfile` for production Gunicorn + WhiteNoise + SQLite containerization
- `docker-compose.yml` for declarative service startup and persistent SQLite volume (`todo_data`)
- `automationTesting.py` for end-to-end automated testing across all routes (`/health/`, `/`, `/add/`, `/edit/<id>/`, `/toggle/<id>/`, `/delete/<id>/`, `/admin/login/`)
- `.github/workflows/ActionsYaml.yaml` for automated testing, Docker image build & container smoke testing, and Docker Hub image push

## Routes

| Method | Route | Purpose |
|---|---|---|
| `GET` | `/` | List all tasks |
| `GET` | `/health/` | JSON health check (`{"status": "healthy"}`) |
| `GET`, `POST` | `/add/` | Create a new task |
| `GET`, `POST` | `/edit/<id>/` | Update an existing task |
| `POST` | `/toggle/<id>/` | Toggle task completion status |
| `POST` | `/delete/<id>/` | Delete a task |
| `GET` | `/admin/login/` | Django admin login page |

## Running with Docker Compose

```bash
docker compose up -d --build
```

Verify the running service:

```bash
curl http://localhost:8000/health/
python automationTesting.py
```

Stop and clean up:

```bash
docker compose down
```

## CI/CD Pipeline (`.github/workflows/ActionsYaml.yaml`)

On every push to `main`:

1. Installs dependencies and runs `manage.py test`, `migrate`, and `collectstatic`.
2. Starts the Gunicorn server and runs `automationTesting.py` against all routes.
3. Builds the Docker image, starts a smoke-test container, and re-runs `automationTesting.py` against the containerized app.
4. Logs in and pushes `:latest` and `:v0.1` to Docker Hub when `DOCKERHUB_USERNAME` and `DOCKERHUB_TOKEN` repository secrets are configured.
