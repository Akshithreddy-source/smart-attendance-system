"""
database.py
Status: IN PROGRESS
"""

import sqlite3

DB_FILE = "attendance.db"

# Timetable plan — 8 classes, 9AM to 6PM
# 45 min class + 15 min break + lunch 12-1PM
# Students arriving after 10 mins = LATE

TIMETABLE = [
    (1,  9,  0,  9, 45),
    (2, 10,  0, 10, 45),
    (3, 11,  0, 11, 45),
    (4, 13,  0, 13, 45),
    (5, 14,  0, 14, 45),
    (6, 15,  0, 15, 45),
    (7, 16,  0, 16, 45),
    (8, 17,  0, 17, 45),
]

def init_db():
    """Create all tables on first run."""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id  TEXT UNIQUE NOT NULL,
            full_name   TEXT NOT NULL,
            class_name  TEXT DEFAULT 'CS-A',
            roll_no     TEXT,
            enrolled_on TEXT DEFAULT (DATE('now'))
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS attendance (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id    TEXT NOT NULL,
            date          TEXT NOT NULL,
            class_no      INTEGER NOT NULL,
            check_in_time TEXT,
            status        TEXT CHECK(status IN ('present','absent','late')),
            marked_by     TEXT DEFAULT 'face',
            UNIQUE(student_id, date, class_no)
        )
    """)

    conn.commit()
    conn.close()
    print("[DB] Database initialized.")
def add_student(student_id, full_name, class_name="CS-A", roll_no=""):
    """Register a new student."""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    try:
        c.execute(
            "INSERT INTO students (student_id, full_name, class_name, roll_no) VALUES (?,?,?,?)",
            (student_id, full_name, class_name, roll_no)
        )
        conn.commit()
        print(f"[DB] Student added: {full_name} ({student_id})")
        return True
    except sqlite3.IntegrityError:
        print(f"[DB] Already exists: {student_id}")
        return False
    finally:
        conn.close()# TODO: remove_student()
# TODO: mark_attendance_face()
# TODO: mark_attendance_manual()
# TODO: get_today_records()
# TODO: get_summary()
