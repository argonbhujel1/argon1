from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    current_app,
)
from flask_login import login_user, logout_user, login_required, current_user
from app.models import (
    verify_admin,
    get_all_settings,
    set_setting,
    get_projects,
    get_project,
    get_services,
    get_experience,
    execute,
    commit,
    fetchone,
    fetchall,
)
from datetime import datetime
import os
import base64
from werkzeug.utils import secure_filename

ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/webp", "image/gif"}
MAX_IMAGE_BYTES = 2 * 1024 * 1024


def image_data_url(file):
    if not file or not file.filename:
        return None
    mime = (file.mimetype or "").lower()
    if mime not in ALLOWED_IMAGE_TYPES:
        raise ValueError("Use JPG, PNG, WEBP or GIF images only.")
    data = file.read(MAX_IMAGE_BYTES + 1)
    if not data:
        return None
    if len(data) > MAX_IMAGE_BYTES:
        raise ValueError("Each image must be 2 MB or smaller.")
    return f"data:{mime};base64,{base64.b64encode(data).decode('ascii')}"

admin_bp = Blueprint("admin", __name__, template_folder="templates")


@admin_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("admin.dashboard"))
    if request.method == "POST":
        user = verify_admin(
            request.form.get("username", ""),
            request.form.get("password", ""),
        )
        if user:
            login_user(user)
            return redirect(url_for("admin.dashboard"))
        flash("Invalid username or password.", "error")
    return render_template("admin/login.html")


@admin_bp.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("admin.login"))


@admin_bp.route("/")
@login_required
def dashboard():
    msg = fetchone("SELECT COUNT(*) AS c FROM messages WHERE is_read=0")
    proj = fetchone("SELECT COUNT(*) AS c FROM projects")
    msg_count = int(msg["c"] if msg else 0)
    proj_count = int(proj["c"] if proj else 0)
    return render_template(
        "admin/dashboard.html",
        msg_count=msg_count,
        proj_count=proj_count,
        settings=get_all_settings(),
    )


@admin_bp.route("/settings", methods=["GET", "POST"])
@login_required
def settings():
    if request.method == "POST":
        try:
            image_keys = {"hero_photo", "about_photo", "gallery_1", "gallery_2", "gallery_3", "gallery_4"}
            for key in request.form:
                if key.startswith("_") or key in image_keys:
                    continue
                set_setting(key, request.form.get(key, ""))
            for key in image_keys:
                if request.form.get(f"clear_{key}"):
                    set_setting(key, "")
                    continue
                uploaded = image_data_url(request.files.get(key))
                if uploaded:
                    set_setting(key, uploaded)
                else:
                    image_url = request.form.get(f"{key}_url", "").strip()
                    if image_url:
                        set_setting(key, image_url)
            flash("Site settings and images saved.", "success")
        except ValueError as exc:
            flash(str(exc), "error")
        return redirect(url_for("admin.settings"))
    return render_template("admin/settings.html", settings=get_all_settings())


@admin_bp.route("/projects")
@login_required
def projects_list():
    return render_template("admin/projects.html", projects=get_projects())


@admin_bp.route("/projects/new", methods=["GET", "POST"])
@login_required
def project_new():
    if request.method == "POST":
        return _save_project(None)
    return render_template("admin/project_form.html", project=None)


@admin_bp.route("/projects/<int:pid>/edit", methods=["GET", "POST"])
@login_required
def project_edit(pid):
    project = get_project(pid)
    if not project:
        flash("Project not found.", "error")
        return redirect(url_for("admin.projects_list"))
    if request.method == "POST":
        return _save_project(pid)
    return render_template("admin/project_form.html", project=project)


def _save_project(pid):
    title = request.form.get("title", "").strip()
    category = request.form.get("category", "").strip()
    description = request.form.get("description", "").strip()
    technologies = request.form.get("technologies", "").strip()
    features = request.form.get("features", "").strip()
    live_url = request.form.get("live_url", "").strip()
    github_url = request.form.get("github_url", "").strip()
    image_url = request.form.get("image_url", "").strip()
    sort_order = int(request.form.get("sort_order") or 0)
    is_featured = 1 if request.form.get("is_featured") else 0

    if not image_url and live_url:
        image_url = f"https://image.thum.io/get/width/1200/crop/800/{live_url}"

    try:
        uploaded = image_data_url(request.files.get("image_file"))
        if uploaded:
            image_url = uploaded
    except ValueError as exc:
        flash(str(exc), "error")
        return redirect(url_for("admin.project_edit", pid=pid)) if pid else redirect(url_for("admin.project_new"))

    if pid:
        execute(
            """UPDATE projects SET title=?, category=?, description=?, technologies=?,
            features=?, live_url=?, github_url=?, image_url=?, sort_order=?, is_featured=?
            WHERE id=?""",
            (
                title,
                category,
                description,
                technologies,
                features,
                live_url,
                github_url,
                image_url,
                sort_order,
                is_featured,
                pid,
            ),
        )
        flash("Project updated.", "success")
    else:
        execute(
            """INSERT INTO projects
            (title, category, description, technologies, features, live_url, github_url,
             image_url, sort_order, is_featured, created_at)
            VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
            (
                title,
                category,
                description,
                technologies,
                features,
                live_url,
                github_url,
                image_url,
                sort_order,
                is_featured,
                datetime.utcnow().isoformat(),
            ),
        )
        flash("Project created.", "success")
    commit()
    return redirect(url_for("admin.projects_list"))


@admin_bp.route("/projects/<int:pid>/delete", methods=["POST"])
@login_required
def project_delete(pid):
    execute("DELETE FROM projects WHERE id=?", (pid,))
    commit()
    flash("Project deleted.", "success")
    return redirect(url_for("admin.projects_list"))


@admin_bp.route("/services", methods=["GET", "POST"])
@login_required
def services_manage():
    if request.method == "POST":
        action = request.form.get("action")
        if action == "add":
            execute(
                "INSERT INTO services (title, description, icon, sort_order) VALUES (?,?,?,?)",
                (
                    request.form.get("title", ""),
                    request.form.get("description", ""),
                    request.form.get("icon", "code"),
                    int(request.form.get("sort_order") or 0),
                ),
            )
            commit()
            flash("Service added.", "success")
        elif action == "update":
            execute(
                "UPDATE services SET title=?, description=?, icon=?, sort_order=? WHERE id=?",
                (
                    request.form.get("title", ""),
                    request.form.get("description", ""),
                    request.form.get("icon", "code"),
                    int(request.form.get("sort_order") or 0),
                    int(request.form.get("id")),
                ),
            )
            commit()
            flash("Service updated.", "success")
        elif action == "delete":
            execute("DELETE FROM services WHERE id=?", (int(request.form.get("id")),))
            commit()
            flash("Service deleted.", "success")
        return redirect(url_for("admin.services_manage"))
    return render_template("admin/services.html", services=get_services())


@admin_bp.route("/experience", methods=["GET", "POST"])
@login_required
def experience_manage():
    if request.method == "POST":
        action = request.form.get("action")
        if action == "add":
            execute(
                """INSERT INTO experience (title, company, company_url, date_range, duties, sort_order)
                VALUES (?,?,?,?,?,?)""",
                (
                    request.form.get("title", ""),
                    request.form.get("company", ""),
                    request.form.get("company_url", ""),
                    request.form.get("date_range", ""),
                    request.form.get("duties", ""),
                    int(request.form.get("sort_order") or 0),
                ),
            )
            commit()
            flash("Experience added.", "success")
        elif action == "update":
            execute(
                """UPDATE experience SET title=?, company=?, company_url=?, date_range=?,
                duties=?, sort_order=? WHERE id=?""",
                (
                    request.form.get("title", ""),
                    request.form.get("company", ""),
                    request.form.get("company_url", ""),
                    request.form.get("date_range", ""),
                    request.form.get("duties", ""),
                    int(request.form.get("sort_order") or 0),
                    int(request.form.get("id")),
                ),
            )
            commit()
            flash("Experience updated.", "success")
        elif action == "delete":
            execute(
                "DELETE FROM experience WHERE id=?", (int(request.form.get("id")),)
            )
            commit()
            flash("Experience deleted.", "success")
        return redirect(url_for("admin.experience_manage"))
    return render_template("admin/experience.html", experiences=get_experience())


@admin_bp.route("/messages")
@login_required
def messages():
    rows = fetchall("SELECT * FROM messages ORDER BY id DESC")
    execute("UPDATE messages SET is_read=1")
    commit()
    return render_template("admin/messages.html", messages=rows)


@admin_bp.route("/messages/<int:mid>/delete", methods=["POST"])
@login_required
def message_delete(mid):
    execute("DELETE FROM messages WHERE id=?", (mid,))
    commit()
    flash("Message deleted.", "success")
    return redirect(url_for("admin.messages"))
