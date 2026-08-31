import os
from pathlib import Path
from flask import Flask
from flask_login import LoginManager

login_manager = LoginManager()
login_manager.login_view = "admin.login"
login_manager.login_message_category = "warning"


def create_app():
    app = Flask(
        __name__,
        static_folder="static",
        template_folder="templates",
    )

    # Load .env if present (local only)
    env_path = Path(__file__).resolve().parent.parent / ".env"
    if env_path.is_file():
        for line in env_path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, _, v = line.partition("=")
            os.environ.setdefault(k.strip(), v.strip())

    app.config["SECRET_KEY"] = os.environ.get(
        "SECRET_KEY", "argon-dev-secret-change-in-production"
    )
    app.config["ADMIN_USERNAME"] = os.environ.get("ADMIN_USERNAME", "admin")
    app.config["ADMIN_PASSWORD"] = os.environ.get("ADMIN_PASSWORD", "admin123")
    app.config["DATABASE_URL"] = os.environ.get("DATABASE_URL", "")

    # SQLite fallback path when DATABASE_URL is empty
    instance = Path(__file__).resolve().parent.parent / "instance"
    instance.mkdir(exist_ok=True)
    app.config["DATABASE"] = str(instance / "portfolio.db")

    app.config["UPLOAD_FOLDER"] = os.path.join(app.static_folder, "uploads")
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    login_manager.init_app(app)

    from app.models import init_db, get_admin_user

    init_db(app)

    @login_manager.user_loader
    def load_user(user_id):
        return get_admin_user(user_id)

    from app.routes import main_bp
    from app.admin import admin_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(admin_bp, url_prefix="/admin")

    return app
