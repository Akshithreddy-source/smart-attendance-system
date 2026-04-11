import sqlite3
from datetime import datetime, date

DB_FILE = "attendance.db"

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
LATE_AFTER_MINS = 10


def init_db():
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
    print("[DB] Database ready.")


def get_current_class():
    now = datetime.now()
    for (cls, sh, sm, eh, em) in TIMETABLE:
        start = now.replace(hour=sh, minute=sm, second=0, microsecond=0)
        end   = now.replace(hour=eh, minute=em, second=0, microsecond=0)
        if start <= now <= end:
            return cls
    return None


def get_status_for_time(check_time):
    for (cls, sh, sm, eh, em) in TIMETABLE:
        start = check_time.replace(hour=sh, minute=sm, second=0, microsecond=0)
        late  = check_time.replace(hour=sh, minute=sm + LATE_AFTER_MINS, second=0, microsecond=0)
        end   = check_time.replace(hour=eh, minute=em, second=0, microsecond=0)
        if start <= check_time <= end:
            return cls, ("present" if check_time <= late else "late")
    return None, None


def add_student(student_id, full_name, class_name="CS-A", roll_no=""):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    try:
        c.execute(
            "INSERT INTO students (student_id, full_name, class_name, roll_no) VALUES (?,?,?,?)",
            (student_id, full_name, class_name, roll_no)
        )
        conn.commit()
        print(f"[DB] Added: {full_name} ({student_id})")
        return True
    except sqlite3.IntegrityError:
        print(f"[DB] Already exists: {student_id}")
        return False
    finally:
        conn.close()


def remove_student(student_id):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("DELETE FROM attendance WHERE student_id=?", (student_id,))
    c.execute("DELETE FROM students WHERE student_id=?", (student_id,))
    conn.commit()
    conn.close()
    print(f"[DB] Removed: {student_id}")


def mark_attendance_face(student_id):
    now = datetime.now()
    cls_no, status = get_status_for_time(now)
    if cls_no is None:
        return False, "No class active"
    today = now.strftime("%Y-%m-%d")
    t_str = now.strftime("%H:%M:%S")
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute(
        "SELECT id FROM attendance WHERE student_id=? AND date=? AND class_no=?",
        (student_id, today, cls_no)
    )
    if c.fetchone():
        conn.close()
        return False, "Already marked"
    c.execute(
        "INSERT INTO attendance (student_id,date,class_no,check_in_time,status,marked_by) VALUES (?,?,?,?,?,?)",
        (student_id, today, cls_no, t_str, status, "face")
    )
    conn.commit()
    conn.close()
    print(f"[DB] {student_id} → Class {cls_no}: {status.upper()} at {t_str}")
    return True, status


def mark_attendance_manual(student_id, class_no, status):
    today = date.today().isoformat()
    now   = datetime.now().strftime("%H:%M:%S")
    conn  = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("""
        INSERT OR REPLACE INTO attendance
        (student_id, date, class_no, check_in_time, status, marked_by)
        VALUES (?,?,?,?,?,?)
    """, (student_id, today, class_no, now, status, "manual"))
    conn.commit()
    conn.close()
    print(f"[DB] MANUAL: {student_id} Class {class_no} → {status.upper()}")
    return True


def get_today_records():
    today = date.today().isoformat()
    conn  = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT student_id, full_name, class_name FROM students ORDER BY full_name")
    students = c.fetchall()
    result = []
    for (sid, name, cls) in students:
        classes = {}
        for (cn, sh, sm, eh, em) in TIMETABLE:
            c.execute(
                "SELECT status, marked_by FROM attendance WHERE student_id=? AND date=? AND class_no=?",
                (sid, today, cn)
            )
            row = c.fetchone()
            classes[str(cn)] = {
                "status": row[0] if row else None,
                "by":     row[1] if row else None
            }
        result.append({"id": sid, "name": name, "class": cls, "classes": classes})
    conn.close()
    return result


def get_summary():
    today = date.today().isoformat()
    conn  = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM students")
    total = c.fetchone()[0]
    c.execute("SELECT COUNT(DISTINCT student_id) FROM attendance WHERE date=? AND status='present'", (today,))
    present = c.fetchone()[0]
    c.execute("SELECT COUNT(DISTINCT student_id) FROM attendance WHERE date=? AND status='late'", (today,))
    late = c.fetchone()[0]
    conn.close()
    absent = max(0, total - present - late)
    rate   = round((present + late) / total * 100, 1) if total else 0
    return {"total": total, "present": present, "late": late, "absent": absent, "rate": rate}


def get_all_students():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT student_id, full_name, class_name, roll_no FROM students ORDER BY full_name")
    rows = c.fetchall()
    conn.close()
    return [{"id": r[0], "name": r[1], "class": r[2], "roll": r[3]} for r in rows]


def get_timetable():
    return [
        {
            "class_no":   cn,
            "start":      f"{sh:02d}:{sm:02d}",
            "end":        f"{eh:02d}:{em:02d}",
            "late_after": f"{sh:02d}:{sm + LATE_AFTER_MINS:02d}"
        }
        for (cn, sh, sm, eh, em) in TIMETABLE
    ]


def get_student_streak(student_id):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("""
        SELECT DISTINCT date FROM attendance
        WHERE student_id=? AND status IN ('present','late')
        ORDER BY date DESC
    """, (student_id,))
    rows = [r[0] for r in c.fetchall()]
    conn.close()
    if not rows:
        return 0
    from datetime import timedelta
    streak = 0
    prev = None
    for d in rows:
        dt = datetime.strptime(d, "%Y-%m-%d").date()
        if prev is None:
            prev = dt; streak = 1
        elif (prev - dt).days == 1:
            streak += 1; prev = dt
        else:
            break
    return streak
