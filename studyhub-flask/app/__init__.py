import os
from flask import Flask
import sentry_sdk
from sentry_sdk.integrations.flask import FlaskIntegration
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect
from flask_login import LoginManager
from .models import db, User
from config import Config, UPLOAD_DIR

csrf = CSRFProtect()
login_manager = LoginManager()
login_manager.login_view = "auth.login"
login_manager.login_message_category = "warning"

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

def create_app():
    app = Flask(__name__, static_folder=None)
    app.config.from_object(Config)

    os.makedirs(UPLOAD_DIR, exist_ok=True)

    # Initialize Sentry for GlitchTip if DSN is provided
    sentry_dsn = os.environ.get("SENTRY_DSN") or getattr(Config, "SENTRY_DSN", None)
    if sentry_dsn:
        sentry_sdk.init(
            dsn=sentry_dsn,
            integrations=[FlaskIntegration()],
            environment=os.environ.get("SENTRY_ENVIRONMENT", getattr(Config, "SENTRY_ENVIRONMENT", "development")),
            traces_sample_rate=float(os.environ.get("SENTRY_TRACES_SAMPLE_RATE", getattr(Config, "SENTRY_TRACES_SAMPLE_RATE", 0.0))),
        )

    db.init_app(app)
    csrf.init_app(app)
    login_manager.init_app(app)

    with app.app_context():
        db.create_all()

    from .auth import auth_bp
    from .main import main_bp
    from .account import account_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(account_bp)

    return app