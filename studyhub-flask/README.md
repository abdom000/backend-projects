# StudyHub

A Flask-based learning hub where users can browse content categories, create posts, comment, and manage their accounts — with optional Sentry/GlitchTip observability and Docker deployment.

## Features

- **User authentication** — register, login, logout with Flask-Login
- **Category browsing** — organize posts by category (Math, Python, etc.)
- **Post management** — create, edit, delete posts with optional image upload
- **Comment system** — authenticated users can comment on posts
- **Account management** — update profile, change password
- **Password reset** — token-based password reset flow
- **Observability** — optional Sentry/GlitchTip integration for error tracking
- **Heartbeat + health** — monitoring endpoints for uptime checks
- **Docker support** — Dockerfile + docker-compose for containerized deployment

## Tech Stack

- Python 3.11+
- Flask
- Flask-SQLAlchemy
- Flask-Login
- Flask-WTF / WTForms
- Werkzeug
- Sentry SDK (Flask)
- SQLite (default) / PostgreSQL (configurable)
- Docker

## Project Structure

```
studyhub-flask/
├── run.py                 # Application entry point
├── config.py              # Configuration (DB, mail, Sentry, etc.)
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── seed.py                # Seed default categories + demo user
├── populate.py            # Populate with sample data
└── app/
    ├── __init__.py        # App factory + extensions
    ├── models.py          # SQLAlchemy models
    ├── forms.py           # WTForms definitions
    ├── auth.py            # Authentication blueprint
    ├── main.py            # Main routes blueprint
    ├── account.py         # Account management blueprint
    ├── static/
    │   └── style.css
    └── templates/
        ├── base.html
        ├── index.html
        ├── login.html
        ├── register.html
        ├── post_detail.html
        ├── create_post.html
        ├── edit_post.html
        ├── category.html
        ├── categories_admin.html
        ├── category_form.html
        ├── account.html
        ├── change_password.html
        ├── forgot_password.html
        └── reset_password.html
```

## How to Run

```bash
# Install dependencies
pip install -r requirements.txt

# Set environment variables (optional defaults provided)
export SECRET_KEY="your-secret-key"
export DATABASE_URL="sqlite:///app.db"

# Seed the database (first time only)
python seed.py

# Start the server
python run.py
```

### Docker

```bash
docker-compose up --build
```

## Notes

- Default database is SQLite (`app.db`) — gitignored, created at runtime
- Sentry/GlitchTip integration is optional; set `SENTRY_DSN` to enable
- Password reset emails are logged to `reset_emails.log` in console mode
