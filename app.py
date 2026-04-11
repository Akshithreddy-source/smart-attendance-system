import base64, os, threading
from flask import Flask, jsonify, request, render_template, session, redirect, url_for
from database import (
    init_db, get_summary, get_today_records, get_all_students,
    get_timetable, get_current_class, get_student_streak,
    add_student, remove_student,
    mark_attendance_manual
)
from attendance_ml import FaceEngine

app    = Flask(__name__)
app.secret_key = "preabs-secret-key-change-me"
engine = FaceEngine()

# ── credentials (change as needed) ────────────────────────────────────────────
ADMIN_USER = "admin"
ADMIN_PASS = "preabs123"

KNOWN_FACES_DIR = "known_faces/"
_cam_thread = None


def logged_in():
    return session.get("auth") is True


# ── Auth ───────────────────────────────────────────────────────────────────────

@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        u = request.form.get("username", "").strip()
        p = request.form.get("password", "").strip()
        if u == ADMIN_USER and p == ADMIN_PASS:
            session["auth"] = True
            return redirect(url_for("dashboard"))
        error = "Invalid username or password"
    return render_template("login.html", error=error)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/")
def dashboard():
    if not logged_in():
        return redirect(url_for("login"))
    return render_template("index.html")


# ── API ────────────────────────────────────────────────────────────────────────

@app.route("/api/summary")
def api_summary():
    if not logged_in(): return jsonify({"error":"unauth"}), 401
    return jsonify(get_summary())


@app.route("/api/timetable")
def api_timetable():
    if not logged_in(): return jsonify({"error":"unauth"}), 401
    return jsonify({"timetable": get_timetable(), "current_class": get_current_class()})


@app.route("/api/attendance/today")
def api_today():
    if not logged_in(): return jsonify({"error":"unauth"}), 401
    return jsonify(get_today_records())


@app.route("/api/students")
def api_students():
    if not logged_in(): return jsonify({"error":"unauth"}), 401
    return jsonify(get_all_students())


@app.route("/api/last_recognized")
def api_last():
    if not logged_in(): return jsonify({"error":"unauth"}), 401
    return jsonify(engine.last_recognized)


@app.route("/api/register", methods=["POST"])
def api_register():
    if not logged_in(): return jsonify({"ok": False}), 401
    d = request.get_json()
    if not d or not d.get("student_id") or not d.get("full_name"):
        return jsonify({"ok": False, "error": "student_id and full_name required"}), 400
    ok = add_student(d["student_id"], d["full_name"], d.get("class_name","CS-A"), d.get("roll_no",""))
    return jsonify({"ok": ok})


@app.route("/api/register_with_photos", methods=["POST"])
def api_register_with_photos():
    """Register student AND save webcam photos sent as base64 from the browser."""
    if not logged_in(): return jsonify({"ok": False}), 401
    d = request.get_json()
    if not d or not d.get("student_id") or not d.get("full_name"):
        return jsonify({"ok": False, "error": "student_id and full_name required"}), 400

    photos = d.get("photos", [])
    if not photos:
        return jsonify({"ok": False, "error": "No photos provided"}), 400

    sid  = d["student_id"].strip()
    name = d["full_name"].strip()
    cls  = d.get("class_name", "CS-A")
    roll = d.get("roll_no", "")

    add_student(sid, name, cls, roll)

    folder = os.path.join(KNOWN_FACES_DIR, f"{sid}_{name.replace(' ', '_')}")
    os.makedirs(folder, exist_ok=True)

    saved = 0
    for i, data_url in enumerate(photos):
        try:
            _, b64 = data_url.split(",", 1)
            with open(os.path.join(folder, f"photo_{i+1}.jpg"), "wb") as f:
                f.write(base64.b64decode(b64))
            saved += 1
        except Exception as e:
            print(f"[REGISTER] Photo {i+1} error: {e}")

    # Hot-reload face engine
    engine.known_encodings.clear()
    engine.known_ids.clear()
    engine.known_names.clear()
    engine.loaded = False
    engine.load_known_faces()

    return jsonify({"ok": True, "saved": saved, "name": name})


@app.route("/api/unregister", methods=["POST"])
def api_unregister():
    if not logged_in(): return jsonify({"ok": False}), 401
    d = request.get_json()
    if not d or not d.get("student_id"): return jsonify({"ok": False}), 400
    remove_student(d["student_id"])
    return jsonify({"ok": True})


@app.route("/api/manual", methods=["POST"])
def api_manual():
    if not logged_in(): return jsonify({"ok": False}), 401
    d = request.get_json()
    if not d: return jsonify({"ok": False}), 400
    ok = mark_attendance_manual(d["student_id"], int(d["class_no"]), d["status"])
    return jsonify({"ok": ok})


@app.route("/api/start_camera", methods=["POST"])
def api_start_camera():
    if not logged_in(): return jsonify({"ok": False}), 401
    global _cam_thread
    if _cam_thread and _cam_thread.is_alive():
        return jsonify({"ok": True, "message": "Already running"})
    if not engine.loaded:
        engine.load_known_faces()
    engine._stop = False
    _cam_thread = threading.Thread(target=engine.run, daemon=True)
    _cam_thread.start()
    return jsonify({"ok": True, "message": "Camera started"})


@app.route("/api/stop_camera", methods=["POST"])
def api_stop_camera():
    if not logged_in(): return jsonify({"ok": False}), 401
    engine._stop = True
    return jsonify({"ok": True, "message": "Camera stopping"})


@app.route("/api/camera_status")
def api_camera_status():
    if not logged_in(): return jsonify({"ok": False}), 401
    running = _cam_thread is not None and _cam_thread.is_alive()
    return jsonify({"running": running})


if __name__ == "__main__":
    init_db()
    print("\n  Preabs — Smart Attendance System")
    print("  Dashboard → http://localhost:5000\n")
    app.run(host="0.0.0.0", port=5000, debug=False)
