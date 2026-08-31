import os
import tempfile
from pathlib import Path
from flask import Flask
from flask_login import LoginManager

login_manager = LoginManager()
login_manager.login_view = "admin.login"
login_manager.login_message_category = "warning"


def _safe_mkdir(path: Path) -> Path:
    """Create directory only if filesystem allows it (not on Vercel read-only)."""
    try:
        path.mkdir(parents=True, exist_ok=True)
        return path
    except OSError:
        # Vercel / serverless: use /tmp which is writable
        tmp = Path(tempfile.gettempdir()) / path.name
        try:
            tmp.mkdir(parents=True, exist_ok=True)
        except OSError:
            pass
        return tmp


def create_app():
    app = Flask(
        __name__,
        static_folder="static",
        template_folder="templates",
    )

    # Load .env if present (local only — not on Vercel)
    env_path = Path(__file__).resolve().parent.parent / ".env"
    if env_path.is_file():
        try:
            for line in env_path.read_text(encoding="utf-8").splitlines():
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, _, v = line.partition("=")
                os.environ.setdefault(k.strip(), v.strip())
        except OSError:
            pass

    app.config["SECRET_KEY"] = os.environ.get(
        "SECRET_KEY", "argon-dev-secret-change-in-production"
    )
    app.config["ADMIN_USERNAME"] = os.environ.get("ADMIN_USERNAME", "admin")
    app.config["ADMIN_PASSWORD"] = os.environ.get("ADMIN_PASSWORD", "admin123")
    app.config["DATABASE_URL"] = os.environ.get("DATABASE_URL", "").strip()

    # SQLite fallback only when no DATABASE_URL (local dev)
    # Never mkdir under /var/task on Vercel
    if not app.config["DATABASE_URL"]:
        root = Path(__file__).resolve().parent.parent
        instance = _safe_mkdir(root / "instance")
        app.config["DATABASE"] = str(instance / "portfolio.db")
    else:
        app.config["DATABASE"] = ""  # unused — Neon is used

    # Uploads: local static folder, or /tmp on serverless
    upload_dir = Path(app.static_folder) / "uploads"
    app.config["UPLOAD_FOLDER"] = str(_safe_mkdir(upload_dir))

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
