# Experiment 15 — Containerization of a Django Todo Application

**Course:** Backend Development  
**Experiment:** 15  
**Student:** Akshat Aditya Singh  
**SAP ID:** 590018789  
**Platform:** Windows 11 + Docker Desktop  
**Application:** Django Todo Manager

## 1. Aim

To package an existing Django Todo application into a Docker image, run it in an isolated container, expose it through host port mapping, and persist SQLite records using a bind-mounted host directory.

## 2. Objectives

- Understand Docker images, containers, ports and bind mounts.
- Define a reproducible environment through a Dockerfile.
- Install Python dependencies inside the image.
- Run the Django application on 0.0.0.0.
- Store SQLite data outside the container's writable layer.
- Verify that records remain available after the container is removed and recreated.

## 3. Application overview

The Todo application uses Django's Model–View–Template architecture. A Task record contains a title, completion status and creation timestamp.

### Functional operations

| Operation | Implementation |
|---|---|
| Create | Add task form |
| Read | Todo list view |
| Update | Edit task and complete/reopen action |
| Delete | Delete action using POST |

## 4. Technology stack

Python 3.12, Django 5.2, SQLite, HTML, CSS, Docker Desktop and Windows PowerShell.

## 5. Container architecture

The Docker image contains the Python runtime, Django dependencies and application source. At runtime, the container serves Django/Gunicorn on port 8000. Docker maps Windows host port 8080 to container port 8000.

The host directory `docker-data/` is mounted at `/app/data`. The database path is configured as `/app/data/db.sqlite3`. Therefore, database writes are stored on the host and are not lost when the container is deleted.

```text
Windows laptop
└── django_todo_app/
    └── docker-data/
        └── db.sqlite3  <── bind mount ──>  /app/data/db.sqlite3
                                          Docker container
                                          Django application :8000
Windows browser: http://localhost:8080
          │
          └── port mapping 8080:8000
```

## 6. Docker implementation

The Dockerfile uses `python:3.12-slim`, sets `/app` as the working directory, installs dependencies from `requirements.txt`, copies application code, creates the data directory and exposes port 8000. Its startup command applies database migrations and starts Gunicorn bound to `0.0.0.0:8000`.

The `.dockerignore` file excludes local virtual environments, Python cache files, Git metadata, secrets and local SQLite files from the image build context.

## 7. Execution procedure

Run the following commands in Windows PowerShell from the Django application directory:

```powershell
docker build -t django-todo:v1 .
docker images
docker run -d --name django-todo -p 8080:8000 -v "${PWD}/docker-data:/app/data" django-todo:v1
docker ps
docker logs django-todo
docker exec django-todo python manage.py check
```

Open http://localhost:8080 and perform the Todo operations.

## 8. Data persistence verification

1. Create a task in the browser.
2. Stop and remove the running container using `docker stop django-todo` and `docker rm django-todo`.
3. Verify that the host-side `docker-data/db.sqlite3` remains present.
4. Start a new container with the same image, port mapping and bind mount.
5. Refresh the application and verify that the previously created task is still visible.

The persistence claim is verified only after this procedure is actually executed on the host machine.

## 9. Screenshot evidence

The following evidence must be captured from the actual Windows machine after running the steps. Do not use illustrative or generated terminal output as proof.

| Evidence | Screenshot file |
|---|---|
| Successful image build | `screenshots/01-docker-build.png` |
| Running container (`docker ps`) | `screenshots/02-container-running.png` |
| Todo application in browser | `screenshots/03-todo-browser.png` |
| Host database in `docker-data` | `screenshots/04-persistent-data-folder.png` |
| Container stopped and removed | `screenshots/05-container-removed.png` |
| Recreated container | `screenshots/06-container-recreated.png` |
| Existing task after recreation | `screenshots/07-data-persisted.png` |

## 10. Result

The application and Docker configuration are prepared for the containerization experiment. Successful execution and data persistence must be demonstrated using the Windows screenshots listed above.

## 11. Learning outcomes

- Differentiated an image from a running container.
- Practised port publishing between host and container.
- Used a bind mount to persist a SQLite database.
- Understood why container-local data disappears when a container is removed.
- Used Docker build, run, ps, logs, exec, stop and rm commands.

## 12. Conclusion

Docker provides a repeatable runtime for the Django Todo application. Mapping the host's `docker-data` directory to the container's `/app/data` directory separates persistent application data from the container lifecycle. The final persistence result should be recorded only after a successful remove-and-recreate test.
