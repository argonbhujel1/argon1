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

# Public portfolio work: only currently active, live websites are listed here.
def active_site_projects():
    return [
    {
        "title": "U.U.C.C. — United Utility And Computing Company",
        "category": "Company Website",
        "description": "Company website and digital solutions platform for software, web development and business technology.",
        "technologies": "Flask,Python,JavaScript,PostgreSQL",
        "live_url": "https://uucc.org.np/",
        "image_url": "https://image.thum.io/get/width/1200/crop/800/noanimate/https://uucc.org.np/",
        "github_url": ""
    },
    {
        "title": "Hotel Grand Garden",
        "category": "Hotel Website",
        "description": "Live hotel website showcasing rooms, facilities, restaurant, events and guest enquiries.",
        "technologies": "Flask,Python,HTML,CSS,JavaScript",
        "live_url": "https://www.hotelgrand.com.np/",
        "image_url": "https://image.thum.io/get/width/1200/crop/800/noanimate/https://www.hotelgrand.com.np/",
        "github_url": "https://github.com/argonbhujel1/hotelgrand"
    },
    {
        "title": "New Vision Academy",
        "category": "School Website",
        "description": "Live school website with admissions, academic information, notices, facilities and contact information.",
        "technologies": "Web Development,HTML,CSS,JavaScript",
        "live_url": "https://www.newvisionacademy.com.np/",
        "image_url": "https://image.thum.io/get/width/1200/crop/800/noanimate/https://www.newvisionacademy.com.np/",
        "github_url": "https://github.com/argonbhujel1/newvisionacademy"
    },
    {
        "title": "Kathmandu Rayzers",
        "category": "Football Club Website",
        "description": "Official digital platform for Kathmandu Rayzers, a Nepal football club, developed with UUCC as Technology Partner.",
        "technologies": "Web Development,JavaScript,HTML,CSS",
        "live_url": "https://kathmandurayzers.uucc.org.np/",
        "image_url": "https://image.thum.io/get/width/1200/crop/800/noanimate/https://kathmandurayzers.uucc.org.np/",
        "github_url": "https://github.com/argonbhujel1/kathmandurayzers"
    },
    {
        "title": "SR Travels",
        "category": "Travel Website",
        "description": "Business website and online presence for SR Travels & Tours.",
        "technologies": "Web Development,HTML,CSS,JavaScript",
        "live_url": "https://srtravels.argan.com.np/",
        "image_url": "https://image.thum.io/get/width/1200/crop/800/noanimate/https://srtravels.argan.com.np/",
        "github_url": ""
    },
    {
        "title": "Dharan Bulls FC",
        "category": "Football Club Website",
        "description": "Official club website concept and digital platform for Dharan Bulls FC, built by UUCC.",
        "technologies": "Flask,Python,JavaScript,PostgreSQL",
        "live_url": "https://dharan-bulls-fc.onrender.com/",
        "github_url": "https://github.com/argonbhujel1/DHARANBULLSFOOTBALLCLUB",
        "image_url": "https://image.thum.io/get/width/1200/crop/800/noanimate/https://dharan-bulls-fc.onrender.com/"
    },
    {
        "title": "Urlabari Interior",
        "category": "Business Website",
        "description": "Live business website and digital presence for Urlabari Interior.",
        "technologies": "Web Development",
        "live_url": "https://www.urlabariinterior.com.np/",
        "image_url": "https://image.thum.io/get/width/1200/crop/800/noanimate/https://www.urlabariinterior.com.np/",
        "github_url": ""
    }
]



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
    projects = active_site_projects()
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
        projects=active_site_projects(),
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
