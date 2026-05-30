# Backend Projects

A curated collection of backend applications built with Python web frameworks — FastAPI, Flask, and Django — demonstrating REST APIs, real-time communication, content management, and database-driven development.

## Projects

- **[Student API](./student-api)** — FastAPI async REST API for managing students, points, and grades with PostgreSQL + Alembic migrations
- **[FastAPI Pizzeria](./fastapi-pizzeria)** — FastAPI pizzeria simulator with SSE streaming, WebSocket chat, and an interactive HTML menu
- **[StudyHub](./studyhub-flask)** — Flask learning hub with categories, posts, comments, auth, password reset, and Docker deployment
- **[Uni Materials Platform](./uni-materials-platform)** — Django web app for uploading, searching, rating, and discussing university study materials

## Skills Covered

- REST API design with FastAPI
- Async database access (SQLAlchemy async + asyncpg)
- Server-Sent Events (SSE) & WebSockets
- ORM modeling & database migrations (SQLAlchemy, Alembic, Django ORM)
- User authentication & authorization
- Form handling & validation (WTForms, Django Forms)
- Template rendering (Jinja2, Django Templates)
- Docker containerization (Dockerfile + docker-compose)
- Observability integration (Sentry / GlitchTip)

## Stack

| Category | Technologies |
|----------|-------------|
| Languages | Python 3 |
| Frameworks | FastAPI, Flask, Django |
| Databases | PostgreSQL, SQLite |
| ORM | SQLAlchemy (async), Django ORM |
| Migration | Alembic, Django migrations |
| Real-time | SSE, WebSockets |
| DevOps | Docker, docker-compose |
| Auth | Flask-Login, Django auth |
| Observability | Sentry SDK |

## Notes

Each project includes a self-contained README with setup instructions. All database files are gitignored and generated at runtime. See individual project READMEs for specific requirements and configuration.
