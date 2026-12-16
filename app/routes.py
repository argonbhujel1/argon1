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
import os
import json
import logging
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError
from html import escape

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
        "image_url": "https://image.thum.io/get/width/1200/crop/800/wait/5/https://uucc.org.np/",
        "github_url": ""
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
        "live_url": "https://dharanbullsfootballclub.onrender.com/",
        "github_url": "https://github.com/argonbhujel1/DHARANBULLSFOOTBALLCLUB",
        "image_url": "https://image.thum.io/get/width/1200/crop/800/wait/5/https://dharanbullsfootballclub.onrender.com/"
    },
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

            # Send a notification through MailMoose. The visitor's address is
            # Reply-To only; the verified UUCC address remains the sender.
            api_key = os.environ.get("MAILMOOSE_API_KEY")
            if api_key:
                safe_name = escape(name)
                safe_email = escape(email)
                safe_subject = escape(subject)
                safe_message = escape(message).replace("\\n", "<br>")
                payload = {
                    "from": os.environ.get("MAILMOOSE_FROM", "argon@uucc.org.np"),
                    "to": ["argon@uucc.org.np"],
                    "reply_to": email,
                    "subject": f"Portfolio contact: {subject}",
                    "body": (
                        f"New contact form message from {name} ({email})\\n"
                        f"Subject: {subject}\\n\\n{message}"
                    ),
                    "html": (
                        f"<h2>New portfolio contact message</h2>"
                        f"<p><strong>Name:</strong> {safe_name}</p>"
                        f"<p><strong>Email:</strong> {safe_email}</p>"
                        f"<p><strong>Subject:</strong> {safe_subject}</p>"
                        f"<p><strong>Message:</strong><br>{safe_message}</p>"
                    ),
                    "campaign": "portfolio_contact",
                    "confirmNewRecipient": True,
                }
                try:
                    req = Request(
                        "https://www.mailmoose.dev/api/v1/messages",
                        data=json.dumps(payload).encode("utf-8"),
                        headers={
                            "Authorization": f"Bearer {api_key}",
                            "Content-Type": "application/json",
                        },
                        method="POST",
                    )
                    with urlopen(req, timeout=12) as response:
                        if response.status not in (200, 201):
                            logging.error("MailMoose contact notification returned HTTP %s", response.status)
                except (HTTPError, URLError, TimeoutError, OSError) as exc:
                    logging.exception("MailMoose contact notification failed: %s", exc)
            else:
                logging.warning("MAILMOOSE_API_KEY is not configured; contact message saved without email notification.")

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
