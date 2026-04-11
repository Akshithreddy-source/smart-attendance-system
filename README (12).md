# Preabs — Smart Attendance System

Face recognition attendance system. Runs on your laptop webcam.

## Setup

```bash
pip3 install -r requirements.txt
python3 run.py
```

Choose option **3** to run both webcam and dashboard together.  
Dashboard opens at **http://localhost:5000**

## First time use

1. Run `python3 run.py` → choose **4** to register students via webcam
2. Or choose **5** to add students without camera (add photos manually to `known_faces/`)
3. Then run again → choose **3** for everything together

## Folder structure

```
preabs/
├── run.py               ← start here
├── app.py               ← Flask web server
├── database.py          ← SQLite database
├── attendance_ml.py     ← face recognition
├── requirements.txt
├── templates/
│   └── index.html       ← dashboard UI
└── known_faces/
    └── STU-001_Name/    ← student photos go here
        ├── photo_1.jpg
        └── photo_2.jpg
```

## Team
Mandapalli Blesson Prem · Akshith Reddy · Akash Choudhary · Rishu Kumar  
Bennett University — Design Thinking & Innovation
