"""
app.py
Status: IN PROGRESS
"""

from flask import Flask, render_template, jsonify

app = Flask(__name__)

@app.route("/")
def dashboard():
    return render_template("index.html")

@app.route("/api/students")
def api_students():
    return jsonify(get_all_students())


@app.route("/api/timetable")
def api_timetable():
    return jsonify({
        "timetable":     get_timetable(),
        "current_class": get_current_class()
    })


@app.route("/api/register", methods=["POST"])
def api_register():
    d = request.get_json()
    if not d or not d.get("student_id") or not d.get("full_name"):
        return jsonify({"ok": False, "error": "student_id and full_name required"}), 400
    ok = add_student(
        d["student_id"], d["full_name"],
        d.get("class_name", "CS-A"), d.get("roll_no", "")
    )
    return jsonify({"ok": ok})
# TODO: /api/unregister
# TODO: /api/manual

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
