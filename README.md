# Argon Bhujel Portfolio — Neon PostgreSQL + Vercel

Flask multi-page portfolio with **Neon Postgres**, **Admin panel**, and **Vercel-ready** deploy.

## Local run (Windows)

1. Extract zip — open folder that contains `run.py` and `app\`.
2. Double-click `START.bat`  
   OR:

```powershell
cd path\to\argon-bhujel-site
python -m pip install -r requirements.txt
python run.py
```

3. Open http://127.0.0.1:5000  
   Admin: http://127.0.0.1:5000/admin/login → `admin` / `admin123`

`.env` file already points to your Neon database. First run creates tables + seed data automatically.

## Vercel deploy

### 1. Push to GitHub

Upload this folder to a GitHub repo.

### 2. Import on Vercel

- New Project → select repo
- Framework: Other
- Root: project root

### 3. Environment Variables (Vercel → Settings → Environment Variables)

| Name | Value |
|------|--------|
| `DATABASE_URL` | `postgresql://neondb_owner:npg_GEciCroFY17k@ep-floral-lab-ae0vgbgq-pooler.c-2.us-east-2.aws.neon.tech/neondb?sslmode=require` |
| `SECRET_KEY` | any long random string |
| `ADMIN_USERNAME` | `admin` |
| `ADMIN_PASSWORD` | strong password |

### 4. Deploy

Vercel uses `vercel.json` → `wsgi.py`. After deploy, open `/admin/login` and edit content.

## CLI deploy

```bash
npm i -g vercel
cd argon-bhujel-site
vercel
# set env vars when prompted or in dashboard
vercel --prod
```

## Notes

- Neon **pooler** URL is used (good for serverless).
- Tables auto-create on first request.
- Do not commit real passwords to public repos; rotate Neon password if repo is public.
- Footer: **BAM DEVELOPERS** is clickable (Admin → Settings → bam_link).
