import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app import create_app

app = create_app()

if __name__ == "__main__":
    print("Starting Argon Bhujel portfolio...")
    print("Site:  http://127.0.0.1:5000")
    print("Admin: http://127.0.0.1:5000/admin/login")
    print("Login: admin / admin123")
    print("DB:    Neon PostgreSQL (if DATABASE_URL set) else SQLite")
    print("-" * 40)
    app.run(debug=True, host="0.0.0.0", port=5000)
