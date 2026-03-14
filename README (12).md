# AttendAI — Smart Attendance System
**Raspberry Pi 4 + OpenCV + face_recognition + Flask**

Automatic attendance using facial recognition on Raspberry Pi, with a live web dashboard.

---

## Team
| Member | Role |
|--------|------|
| Member 1 | ML — face detection & recognition |
| Member 2 | Raspberry Pi hardware & camera |
| Member 3 | UI/UX — web dashboard |
| Member 4 | Documentation & testing |

---

## Current Progress

| Component | Status |
|-----------|--------|
| Dashboard UI | ✅ Done |
| Timetable structure (8 classes, 9AM–6PM) | ✅ Done |
| Student register / remove | ✅ Done |
| Face encoding loader (ML) | ⏳ In progress |
| Real-time face recognition loop | ⏳ In progress |
| Database (SQLite) | ⏳ In progress |
| Attendance marking — present / late | ⏳ In progress |
| Manual present / absent override | ⏳ In progress |
| CSV / PDF export | ⏳ In progress |

---

## How to Run (current state)
```bash
pip3 install -r requirements.txt
python3 app.py
```
Open browser at `http://localhost:5000`

---

## Planned System
1. USB webcam on Raspberry Pi captures live video
2. HOG detector (OpenCV) finds face locations in each frame
3. Deep neural network encodes face → 128-D vector
4. Euclidean distance compares to known student encodings
5. Match above 50% confidence → student recognized
6. Present if within 10 min of class start, Late if after
7. Flask API pushes live data to the web dashboard

## Timetable
9 AM – 6 PM · 8 classes · 45 min each · 15 min break · Lunch 12–1 PM · Late after 10 mins
