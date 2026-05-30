# Student API

A FastAPI-based REST API for managing students, tracking academic points, and assigning grades with group-level statistics.

## Features

- **Student CRUD** — create students with name, group, and initial points
- **Points system** — add points to existing students
- **Grade assignment** — auto-assigns a grade based on points threshold (>= 86 → 5, else 2)
- **Group statistics** — aggregate average points and average grade per group
- **Async PostgreSQL** — built with SQLAlchemy async + asyncpg
- **Database migrations** — Alembic for schema versioning

## Tech Stack

- Python 3.11+
- FastAPI
- SQLAlchemy (async)
- asyncpg / PostgreSQL
- Alembic
- Pydantic
- Uvicorn

## Project Structure

```
student-api/
├── main.py              # FastAPI app + route definitions
├── database.py          # Async engine + session factory
├── models.py            # SQLAlchemy ORM models (Student, Grade)
├── schemas.py           # Pydantic request/response models
├── alembic.ini          # Alembic configuration
├── requirements.txt
└── alembic/
    ├── env.py
    ├── script.py.mako
    └── versions/
        └── 5e63fe57f876_create_tables.py
```

## How to Run

```bash
# Install dependencies
pip install -r requirements.txt

# Set database URL (default: postgresql+asyncpg://postgres:postgres@localhost:5432/studentdb)
export DATABASE_URL="postgresql+asyncpg://user:pass@host:port/dbname"

# Run migrations
alembic upgrade head

# Start the server
uvicorn main:app --reload
```

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | `/student` | Create a student |
| POST | `/add_points` | Add points to a student |
| POST | `/grade` | Assign a grade to a student |
| GET | `/stat` | Group-level statistics |

## Notes

- Requires a running PostgreSQL instance
- Default connection string is `postgresql+asyncpg://postgres:postgres@localhost:5432/studentdb`
