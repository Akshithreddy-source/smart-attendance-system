"""
attendance_ml.py
Status: IN PROGRESS

ML Pipeline (planned):
  1. cv2.VideoCapture(0)       — grab frame from USB webcam
  2. face_locations()          — HOG model detects faces in frame
  3. face_encodings()          — DNN converts face to 128-D vector
  4. face_distance()           — Euclidean distance vs known students
  5. threshold check           — confidence above 50% = recognized
  6. mark_attendance_face()    — write to database with timetable logic
  7. cv2.rectangle()           — draw box and name on frame
"""

import cv2
import face_recognition
import numpy as np
import os

KNOWN_FACES_DIR = "known_faces/"
CAMERA_INDEX    = 0
MODEL           = "hog"
CONFIDENCE_MIN  = 50.0


class FaceEngine:

    def __init__(self):
        self.known_encodings = []
        self.known_ids       = []
        self.known_names     = []
        self.last_recognized = {"name": "—", "id": "—"}

def load_known_faces(self):
        """
        Walk known_faces/ directory.
        Each subfolder = one student (named STUDENTID_First_Last).
        Each image → HOG detect → DNN encode → store 128-D vector.
        """
        if not os.path.exists(KNOWN_FACES_DIR):
            os.makedirs(KNOWN_FACES_DIR)
            print(f"[ML] Created {KNOWN_FACES_DIR} — add student photo folders here")
            return

        count = 0
        for folder in sorted(os.listdir(KNOWN_FACES_DIR)):
            path = os.path.join(KNOWN_FACES_DIR, folder)
            if not os.path.isdir(path):
                continue
            parts      = folder.split("_", 1)
            student_id = parts[0]
            full_name  = parts[1].replace("_", " ") if len(parts) > 1 else folder

            for img_file in sorted(os.listdir(path)):
                if not img_file.lower().endswith((".jpg", ".jpeg", ".png")):
                    continue
                image     = face_recognition.load_image_file(os.path.join(path, img_file))
                locs      = face_recognition.face_locations(image, model=MODEL)
                encodings = face_recognition.face_encodings(image, locs)
                if encodings:
                    self.known_encodings.append(encodings[0])
                    self.known_ids.append(student_id)
                    self.known_names.append(full_name)
                    count += 1

        self.loaded = True
        print(f"[ML] Loaded {count} samples for {len(set(self.known_ids))} students")

    # ── DONE: Register new student via webcam ─────────────────────

    def register_student(self, student_id, full_name, num_photos=5):
        """
        Open webcam, capture face photos, save to known_faces/.
        Press SPACE to capture, Q to quit.
        """
        folder = os.path.join(
            KNOWN_FACES_DIR,
            f"{student_id}_{full_name.replace(' ', '_')}"
        )
        os.makedirs(folder, exist_ok=True)

        cap = cv2.VideoCapture(CAMERA_INDEX)
        if not cap.isOpened():
            print("[ERROR] Cannot open camera")
            return 0

        print(f"[REGISTER] Capturing for {full_name}. SPACE = capture, Q = quit")
        captured = 0

        while captured < num_photos:
            ret, frame = cap.read()
            if not ret:
                break
            small = cv2.resize(frame, (0, 0), fx=0.5, fy=0.5)
            rgb   = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)
            locs  = face_recognition.face_locations(rgb, model=MODEL)

            cv2.putText(frame, f"{full_name} ({captured}/{num_photos})",
                        (10, 28), cv2.FONT_HERSHEY_DUPLEX, 0.6, (61, 214, 140), 1)
            cv2.putText(frame, "SPACE to capture  |  Q to quit",
                        (10, 52), cv2.FONT_HERSHEY_DUPLEX, 0.5, (180, 180, 180), 1)
            if locs:
                t, r, b, l = [v * 2 for v in locs[0]]
                cv2.rectangle(frame, (l, t), (r, b), (61, 214, 140), 2)

            cv2.imshow(f"Register: {full_name}", frame)
            key = cv2.waitKey(1) & 0xFF
            if key == ord(' ') and locs:
                cv2.imwrite(os.path.join(folder, f"photo_{captured+1}.jpg"), frame)
                captured += 1
                print(f"  Saved photo {captured}/{num_photos}")
            elif key == ord('q'):
                break

        cap.release()
        cv2.destroyAllWindows()
        print(f"[REGISTER] Done — {captured} photos saved for {full_name}")
        return captured    
 def run(self):
        # TODO: open webcam loop, call _process_frame every 3rd frame,
        # call _draw_overlay every frame, show with cv2.imshow
        raise NotImplementedError("Recognition loop — coming in next phase")
    # TODO: _process_frame()
    # TODO: _draw_overlay()
    # TODO: register_student()
