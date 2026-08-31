"""Database layer — Neon PostgreSQL (production) or SQLite (local fallback)."""
import os
import re
from datetime import datetime
from flask import current_app, g
from flask_login import UserMixin

# ---------------------------------------------------------------------------
# Connection helpers
# ---------------------------------------------------------------------------

def _is_postgres(url: str) -> bool:
    return bool(url) and url.startswith(("postgres://", "postgresql://"))


def _normalize_pg_url(url: str) -> str:
    """Vercel/Heroku sometimes use postgres:// — psycopg2 wants postgresql://"""
    if url.startswith("postgres://"):
        url = "postgresql://" + url[len("postgres://") :]
    # channel_binding can cause issues with some drivers; keep sslmode
    url = re.sub(r"[&?]channel_binding=require", "", url)
    return url


def get_db():
    if "db" in g:
        return g.db

    url = current_app.config.get("DATABASE_URL") or os.environ.get("DATABASE_URL", "")
    if _is_postgres(url):
        import psycopg2
        from psycopg2.extras import RealDictCursor

        conn = psycopg2.connect(_normalize_pg_url(url), cursor_factory=RealDictCursor)
        conn.autocommit = False
        g.db = conn
        g.db_kind = "postgres"
    else:
        import sqlite3

        path = current_app.config.get("DATABASE") or "portfolio.db"
        conn = sqlite3.connect(path)
        conn.row_factory = sqlite3.Row
        g.db = conn
        g.db_kind = "sqlite"
    return g.db


def close_db(e=None):
    db = g.pop("db", None)
    g.pop("db_kind", None)
    if db is not None:
        db.close()


def _ph():
    """Placeholder: %s for Postgres, ? for SQLite."""
    return "%s" if g.get("db_kind") == "postgres" else "?"


def execute(sql, params=None):
    """Run SQL with correct placeholders. Converts ? → %s for Postgres."""
    db = get_db()
    params = params or ()
    if g.get("db_kind") == "postgres":
        sql = sql.replace("?", "%s")
        cur = db.cursor()
        cur.execute(sql, params)
        return cur
    cur = db.execute(sql, params)
    return cur


def commit():
    get_db().commit()


def fetchone(sql, params=None):
    cur = execute(sql, params)
    row = cur.fetchone()
    return row


def fetchall(sql, params=None):
    cur = execute(sql, params)
    return cur.fetchall()


# ---------------------------------------------------------------------------
# Auth
# ---------------------------------------------------------------------------

class AdminUser(UserMixin):
    def __init__(self, id, username):
        self.id = id
        self.username = username


def get_admin_user(user_id):
    if str(user_id) == "1":
        return AdminUser("1", current_app.config["ADMIN_USERNAME"])
    return None


def verify_admin(username, password):
    if (
        username == current_app.config["ADMIN_USERNAME"]
        and password == current_app.config["ADMIN_PASSWORD"]
    ):
        return AdminUser("1", username)
    return None


# ---------------------------------------------------------------------------
# Schema + seed
# ---------------------------------------------------------------------------

def init_db(app):
    with app.app_context():
        db = get_db()
        kind = g.get("db_kind")

        if kind == "postgres":
            cur = db.cursor()
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS settings (
                    key TEXT PRIMARY KEY,
                    value TEXT
                );
                """
            )
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS projects (
                    id SERIAL PRIMARY KEY,
                    title TEXT NOT NULL,
                    category TEXT,
                    description TEXT,
                    technologies TEXT,
                    features TEXT,
                    live_url TEXT,
                    github_url TEXT,
                    image_url TEXT,
                    sort_order INTEGER DEFAULT 0,
                    is_featured INTEGER DEFAULT 1,
                    created_at TEXT
                );
                """
            )
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS services (
                    id SERIAL PRIMARY KEY,
                    title TEXT NOT NULL,
                    description TEXT,
                    icon TEXT,
                    sort_order INTEGER DEFAULT 0
                );
                """
            )
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS experience (
                    id SERIAL PRIMARY KEY,
                    title TEXT NOT NULL,
                    company TEXT,
                    company_url TEXT,
                    date_range TEXT,
                    duties TEXT,
                    sort_order INTEGER DEFAULT 0
                );
                """
            )
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS messages (
                    id SERIAL PRIMARY KEY,
                    name TEXT,
                    email TEXT,
                    subject TEXT,
                    message TEXT,
                    created_at TEXT,
                    is_read INTEGER DEFAULT 0
                );
                """
            )
            db.commit()
        else:
            db.executescript(
                """
                CREATE TABLE IF NOT EXISTS settings (
                    key TEXT PRIMARY KEY,
                    value TEXT
                );
                CREATE TABLE IF NOT EXISTS projects (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    category TEXT,
                    description TEXT,
                    technologies TEXT,
                    features TEXT,
                    live_url TEXT,
                    github_url TEXT,
                    image_url TEXT,
                    sort_order INTEGER DEFAULT 0,
                    is_featured INTEGER DEFAULT 1,
                    created_at TEXT
                );
                CREATE TABLE IF NOT EXISTS services (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    description TEXT,
                    icon TEXT,
                    sort_order INTEGER DEFAULT 0
                );
                CREATE TABLE IF NOT EXISTS experience (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    company TEXT,
                    company_url TEXT,
                    date_range TEXT,
                    duties TEXT,
                    sort_order INTEGER DEFAULT 0
                );
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT,
                    email TEXT,
                    subject TEXT,
                    message TEXT,
                    created_at TEXT,
                    is_read INTEGER DEFAULT 0
                );
                """
            )
            db.commit()

        seed_defaults()
    app.teardown_appcontext(close_db)


def seed_defaults():
    defaults = {
        "site_title": "Argon Bhujel | Full-Stack Developer & Web Developer",
        "site_description": "Argon Bhujel is a Full-Stack Developer, Web Developer and UI/UX Designer from Urlabari, Morang, Nepal.",
        "hero_name": "ARGON BHUJEL",
        "hero_roles": "Full-Stack Developer | Web Developer | UI/UX Designer",
        "hero_intro": "I build modern, responsive and user-friendly websites and web applications that turn ideas into practical digital solutions.",
        "hero_tech": "Python • Flask • JavaScript • UI/UX • Web Applications",
        "hero_photo": "https://i.ibb.co/84n1wXTZ/1.jpg",
        "about_photo": "https://i.ibb.co/39Yv7WPh/2.jpg",
        "about_text": "I am Argon Bhujel, a Full-Stack Developer, Web Developer and UI/UX Designer from Urlabari, Morang, Nepal. I focus on building modern, responsive and user-friendly digital solutions for businesses and organizations.\n\nI work mainly with Python, Flask, JavaScript, HTML, CSS and database technologies. I have experience developing business websites, restaurant and hotel management systems, QR ordering platforms and custom web applications.\n\nAlongside development, I have practical experience in ISP customer support, remote troubleshooting, network monitoring and resolving internet connectivity issues.",
        "location": "Urlabari, Morang, Nepal",
        "email_primary": "argonbhujel1@gmail.com",
        "email_secondary": "contact@arganbhujel.info.np",
        "phone_1": "9712031505",
        "phone_2": "9714064931",
        "availability": "Available for Freelance / Full-Time Opportunities",
        "github": "https://github.com/argonbhujel1",
        "linkedin": "https://www.linkedin.com/in/argon-bhujel-332666344/",
        "facebook": "https://www.facebook.com/profile.php?id=61590333674545",
        "instagram": "https://www.instagram.com/argon_bhujel_017/",
        "youtube": "https://www.youtube.com/@Argan_017",
        "gallery_1": "https://i.ibb.co/84n1wXTZ/1.jpg",
        "gallery_2": "https://i.ibb.co/39Yv7WPh/2.jpg",
        "gallery_3": "https://i.ibb.co/WW92qNk2/3.jpg",
        "gallery_4": "https://i.ibb.co/tP8CKL4N/4.jpg",
        "testimonial": "Professional, responsive and dedicated to delivering practical digital solutions.",
        "testimonial_author": "Client Feedback",
        "testimonial_meta": "Website / Web Application Project",
        "education_degree": "+2 in Computer Engineering",
        "education_school": "Shree Mahendra Secondary School",
        "education_year": "2081",
        "education_training": "Flask / Python Web Development\nWeb Development\nUI/UX Design\nNetworking & IT Support",
        "bam_link": "https://github.com/argonbhujel1",
        "skills_frontend": "HTML5,CSS3,JavaScript,Bootstrap,React,Vite,Responsive Web Design,UI/UX Design",
        "skills_backend": "Python,Flask,Django,REST API,Server-Side Development,Authentication & Authorization,CRUD Application Development",
        "skills_database": "SQLite,MySQL,PostgreSQL,MongoDB,Database Design",
        "skills_network": "MikroTik,Huawei OLT,PON / EPON,Linux,Network Troubleshooting,Internet Connectivity Troubleshooting,Router & Gateway Troubleshooting,Remote Technical Support",
        "skills_tools": "Git,GitHub,VS Code,Cloudflare,Vercel,Render,Postman,Figma,cPanel",
    }
    for k, v in defaults.items():
        row = fetchone("SELECT 1 AS x FROM settings WHERE key=?", (k,))
        if not row:
            execute("INSERT INTO settings (key, value) VALUES (?, ?)", (k, v))

    count_row = fetchone("SELECT COUNT(*) AS c FROM projects")
    count = int(count_row["c"] if count_row else 0)
    if count == 0:
        projects = [
            (
                "99 BHANSA",
                "Restaurant Management",
                "A complete digital restaurant platform designed to modernize restaurant operations and customer ordering. The system combines a responsive restaurant website, digital menu, QR-based table ordering and restaurant management features into a single platform.",
                "Flask,Python,PostgreSQL,HTML,CSS,JavaScript",
                "QR-based table ordering\nDigital menu & Kitchen Display System\nOnline, dine-in & takeaway ordering\nOrder status & table-based management",
                "https://99-roan.vercel.app/",
                "https://github.com/argonbhujel1/99",
                "https://image.thum.io/get/width/1200/crop/800/https://99-roan.vercel.app/",
                1,
                1,
            ),
            (
                "HOTEL GRAND",
                "Hotel Management",
                "A modern hotel website and management platform developed for Hotel Grand Garden. The project provides an online presence for the hotel while supporting room information, booking-related features and digital customer interaction.",
                "Flask,Python,SQLite,HTML5,CSS3,JavaScript,Bootstrap",
                "Hotel website & room management\nBooking system & room information\nResponsive design\nContact and inquiry features",
                "https://www.hotelgrand.com.np/",
                "https://github.com/argonbhujel1/hotelgrand",
                "https://image.thum.io/get/width/1200/crop/800/https://www.hotelgrand.com.np/",
                2,
                1,
            ),
            (
                "NEW VISION ACADEMY",
                "School Website",
                "A modern educational website developed for New Vision Academy to provide students, parents and visitors with easy access to school information, academics, admission and school activities.",
                "HTML5,CSS3,JavaScript,Bootstrap",
                "Modern school website\nAdmission & academic information\nResponsive & mobile-friendly\nSEO-friendly structure",
                "http://newvisionacademy.com.np/",
                "https://github.com/argonbhujel1/newvisionacademy",
                "https://image.thum.io/get/width/1200/crop/800/http://newvisionacademy.com.np/",
                3,
                1,
            ),
            (
                "BAM",
                "Business Website",
                "Business / Development website project. Explore the source code on GitHub for implementation details.",
                "Web Development",
                "",
                "",
                "https://github.com/argonbhujel1/bam",
                "",
                4,
                0,
            ),
            (
                "MMS",
                "Web Application",
                "Web application project. View the repository for more details and source code.",
                "Web Application",
                "",
                "",
                "https://github.com/argonbhujel1/mms",
                "",
                5,
                0,
            ),
        ]
        now = datetime.utcnow().isoformat()
        for p in projects:
            execute(
                """INSERT INTO projects
                (title, category, description, technologies, features, live_url, github_url, image_url, sort_order, is_featured, created_at)
                VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
                (*p, now),
            )

    sc = fetchone("SELECT COUNT(*) AS c FROM services")
    if int(sc["c"] if sc else 0) == 0:
        services = [
            ("Web Development", "Modern, responsive and scalable websites and web applications tailored to business requirements.", "code", 1),
            ("UI/UX Design", "Clean, modern and user-friendly interfaces focused on usability and excellent user experience.", "layout", 2),
            ("Business Website", "Professional websites for businesses, hotels, restaurants, schools and organizations.", "box", 3),
            ("Web Application", "Custom applications with dashboards, authentication, databases, APIs and management features.", "app", 4),
            ("Restaurant / Hotel Systems", "Customized platforms for bookings, rooms, tables, orders and administrative management.", "home", 5),
            ("QR Ordering Systems", "QR-based digital menu and ordering platforms for restaurants and hospitality businesses.", "grid", 6),
        ]
        for t, d, i, o in services:
            execute(
                "INSERT INTO services (title, description, icon, sort_order) VALUES (?,?,?,?)",
                (t, d, i, o),
            )

    ec = fetchone("SELECT COUNT(*) AS c FROM experience")
    if int(ec["c"] if ec else 0) == 0:
        execute(
            """INSERT INTO experience (title, company, company_url, date_range, duties, sort_order)
            VALUES (?,?,?,?,?,?)""",
            (
                "Customer Care / Technical Support",
                "iZone Internet Pvt. Ltd.",
                "https://izone.net.np/",
                "2023 – Present",
                "Providing customer support for internet-related issues\nTroubleshooting slow internet and connectivity problems\nDiagnosing and resolving issues remotely\nChecking routers, gateways and network connectivity\nAssisting customers with network configuration\nMonitoring and troubleshooting internet service issues\nEscalating complex network problems\nProviding technical assistance",
                1,
            ),
        )
        execute(
            """INSERT INTO experience (title, company, company_url, date_range, duties, sort_order)
            VALUES (?,?,?,?,?,?)""",
            (
                "Waiter",
                "Hotel Grand Garden",
                "",
                "2025 – 2026",
                "Providing food and beverage service\nTaking customer orders\nMaintaining table setup and cleanliness\nCoordinating with kitchen and restaurant staff\nAssisting customers",
                2,
            ),
        )
    commit()


# ---------------------------------------------------------------------------
# Settings / content helpers
# ---------------------------------------------------------------------------

def get_setting(key, default=""):
    row = fetchone("SELECT value FROM settings WHERE key=?", (key,))
    if not row:
        return default
    return row["value"] if isinstance(row, dict) else row[0]


def get_all_settings():
    rows = fetchall("SELECT key, value FROM settings")
    out = {}
    for r in rows:
        if isinstance(r, dict):
            out[r["key"]] = r["value"]
        else:
            out[r[0]] = r[1]
    return out


def set_setting(key, value):
    execute("DELETE FROM settings WHERE key=?", (key,))
    execute("INSERT INTO settings (key, value) VALUES (?, ?)", (key, value))
    commit()


def get_projects(featured_only=False):
    if featured_only:
        return fetchall(
            "SELECT * FROM projects WHERE is_featured=1 ORDER BY sort_order, id"
        )
    return fetchall("SELECT * FROM projects ORDER BY sort_order, id")


def get_project(pid):
    return fetchone("SELECT * FROM projects WHERE id=?", (pid,))


def get_services():
    return fetchall("SELECT * FROM services ORDER BY sort_order, id")


def get_experience():
    return fetchall("SELECT * FROM experience ORDER BY sort_order, id")


def split_lines(text):
    if not text:
        return []
    return [l.strip() for l in text.replace("\r", "").split("\n") if l.strip()]


def split_csv(text):
    if not text:
        return []
    return [t.strip() for t in text.split(",") if t.strip()]
