"""
run.py — Preabs Entry Point

Opens the full web UI at http://localhost:5000
Login: admin / preabs123
"""

from database import init_db
from app import app

if __name__ == "__main__":
    print("=" * 42)
    print("  Preabs — Smart Attendance System")
    print("=" * 42)
    init_db()
    print("\n  Open → http://localhost:5000")
    print("  Login: admin / preabs123\n")
    app.run(host="0.0.0.0", port=5000, debug=False)
