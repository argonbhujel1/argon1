from flask import Blueprint, render_template, request, redirect, url_for, flash
from app.models import (
    get_all_settings,
    get_projects,
    get_services,
    get_experience,
    split_lines,
    split_csv,
    execute,
    commit,
)
from datetime import datetime

main_bp = Blueprint("main", __name__)


def ctx():
    s = get_all_settings()
    return {
        "s": s,
        "settings": s,
        "split_lines": split_lines,
        "split_csv": split_csv,
    }


@main_bp.route("/")
def index():
    # Convert database rows to plain dictionaries so Jinja's JSON serializer
    # works with both SQLite (local) and PostgreSQL/Neon (production).
    projects = [dict(row) for row in get_projects()]
    services = [dict(row) for row in get_services()]
    experiences = [dict(row) for row in get_experience()]
    return render_template(
        "index.html",
        projects=projects,
        services=services,
        experiences=experiences,
        **ctx(),
    )


@main_bp.route("/about")
def about():
    return render_template("about.html", **ctx())


@main_bp.route("/skills")
def skills():
    return render_template("skills.html", **ctx())


@main_bp.route("/experience")
def experience():
    return render_template(
        "experience.html",
        experiences=get_experience(),
        **ctx(),
    )


@main_bp.route("/projects")
def projects():
    return render_template(
        "projects.html",
        projects=get_projects(),
        **ctx(),
    )


@main_bp.route("/services")
def services():
    return render_template(
        "services.html",
        services=get_services(),
        **ctx(),
    )


@main_bp.route("/education")
def education():
    return render_template("education.html", **ctx())


@main_bp.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        subject = request.form.get("subject", "").strip()
        message = request.form.get("message", "").strip()
        if name and email and subject and message:
            execute(
                "INSERT INTO messages (name, email, subject, message, created_at) VALUES (?,?,?,?,?)",
                (name, email, subject, message, datetime.utcnow().isoformat()),
            )
            commit()
            flash("Thank you! Your message has been received.", "success")
            return redirect(url_for("main.contact"))
        flash("Please fill all fields.", "error")
    return render_template("contact.html", **ctx())


@main_bp.route("/robots.txt")
def robots():
    return (
        "User-agent: *\nAllow: /\nSitemap: https://argan.com.np/sitemap.xml\n",
        200,
        {"Content-Type": "text/plain"},
    )
