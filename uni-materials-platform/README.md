# Uni Materials Platform

A Django web application for uploading, browsing, searching, rating, and commenting on university study materials.

## Features

- **Material upload** — authenticated users can upload files with title, description, subject, and instructor metadata
- **Browsing & search** — full-text search across title, subject, and instructor fields
- **Rating system** — users can rate materials on a 1–5 scale; average rating displayed per material
- **Comments** — authenticated users can leave comments on materials
- **User authentication** — register, login, logout
- **Django admin** — built-in admin interface for managing materials, comments, and ratings
- **File management** — uploaded files stored in a `media/` directory

## Tech Stack

- Python 3.11+
- Django 4.2
- SQLite (default)
- HTML / CSS

## Project Structure

```
uni-materials-platform/
├── manage.py                    # Django CLI entry point
├── requirements.txt
├── uni_materials/
│   ├── settings.py              # Django project configuration
│   ├── urls.py                  # Root URL configuration
│   ├── wsgi.py
│   └── asgi.py
├── materials/
│   ├── admin.py                 # Admin registration
│   ├── apps.py
│   ├── models.py                # Material, Comment, Rating models
│   ├── forms.py                 # ModelForms for each model
│   ├── views.py                 # CRUD views + search
│   ├── urls.py                  # App URL routes
│   ├── tests.py
│   └── migrations/
│       └── 0001_initial.py
├── templates/
│   ├── base.html
│   ├── materials/
│   │   ├── material_list.html
│   │   ├── material_detail.html
│   │   └── upload_material.html
│   └── registration/
│       ├── login.html
│       └── register.html
└── static/
    └── css/
        └── style.css
```

## How to Run

```bash
# Install dependencies
pip install -r requirements.txt

# Run migrations
python manage.py migrate

# Create a superuser (optional, for admin access)
python manage.py createsuperuser

# Start the development server
python manage.py runserver
```

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/` | Material list with search |
| GET | `/upload/` | Upload material form |
| GET | `/register/` | User registration |
| GET | `/<id>/` | Material detail view |
| POST | `/<id>/comment/` | Add a comment |
| POST | `/<id>/rate/` | Add/update a rating |
| GET | `/login/` | User login |
| GET | `/logout/` | User logout |
| GET | `/admin/` | Django admin interface |

## Notes

- Default database is SQLite (`db.sqlite3`) — gitignored, created at runtime
- The Django `SECRET_KEY` in `settings.py` is a development default and should be changed for production
- File uploads are stored in `media/` (gitignored)
