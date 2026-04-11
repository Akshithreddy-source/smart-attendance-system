import cv2
import face_recognition
import numpy as np
import os
import time
from datetime import datetime
from database import mark_attendance_face, get_summary

KNOWN_FACES_DIR = "known_faces/"
CAMERA_INDEX    = 0
FRAME_SCALE     = 0.5
MODEL           = "hog"
CONFIDENCE_MIN  = 50.0
COOLDOWN_SECS   = 60


class FaceEngine:

    def __init__(self):
        self.known_encodings  = []
        self.known_ids        = []
        self.known_names      = []
        self.loaded           = False
        self.cooldown         = {}
        self.current_boxes    = []
        self.last_recognized  = {"name": "—", "id": "—"}
        self._stop            = False

    def load_known_faces(self):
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

    def run(self):
        if not self.loaded:
            self.load_known_faces()
        cap = cv2.VideoCapture(CAMERA_INDEX)
        if not cap.isOpened():
            print("[ERROR] Cannot open camera. Make sure webcam is connected.")
            return
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        print("[ML] Webcam running. Press Q to stop.")
        n = 0
        while not self._stop:
            ret, frame = cap.read()
            if not ret:
                break
            n += 1
            if n % 3 == 0:
                self._process(frame)
            self._draw(frame)
            cv2.imshow("Preabs — Face Recognition  (Q to quit)", frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        cap.release()
        cv2.destroyAllWindows()
        print("[ML] Stopped.")

    def _process(self, frame):
        small = cv2.resize(frame, (0, 0), fx=FRAME_SCALE, fy=FRAME_SCALE)
        rgb   = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)
        locs  = face_recognition.face_locations(rgb, model=MODEL)
        if not locs:
            self.current_boxes = []
            return
        encs  = face_recognition.face_encodings(rgb, locs)
        boxes = []
        for enc, loc in zip(encs, locs):
            name = "Unknown"; sid = None; conf = 0.0
            if self.known_encodings:
                dists = face_recognition.face_distance(self.known_encodings, enc)
                best  = int(np.argmin(dists))
                conf  = round((1.0 - float(dists[best])) * 100, 1)
                if conf >= CONFIDENCE_MIN:
                    sid  = self.known_ids[best]
                    name = self.known_names[best]
                    now  = time.time()
                    if now - self.cooldown.get(sid, 0) > COOLDOWN_SECS:
                        ok, status = mark_attendance_face(sid)
                        if ok:
                            self.cooldown[sid] = now
                            self.last_recognized = {"name": name, "id": sid}
            sc = int(1 / FRAME_SCALE)
            t, r, b, l = [v * sc for v in loc]
            boxes.append({"coords": (t, r, b, l), "name": name, "known": sid is not None})
        self.current_boxes = boxes

    def _draw(self, frame):
        for box in self.current_boxes:
            t, r, b, l = box["coords"]
            col = (39, 174, 96) if box["known"] else (231, 76, 60)
            cv2.rectangle(frame, (l, t), (r, b), col, 2)
            cv2.rectangle(frame, (l, b - 26), (r, b), col, cv2.FILLED)
            cv2.putText(frame, box["name"], (l + 5, b - 7),
                        cv2.FONT_HERSHEY_DUPLEX, 0.5, (255, 255, 255), 1)
        s = get_summary()
        cv2.putText(frame, datetime.now().strftime("%H:%M:%S"),
                    (10, 22), cv2.FONT_HERSHEY_DUPLEX, 0.5, (150, 150, 150), 1)
        cv2.putText(frame, f"Present: {s['present']}  Late: {s['late']}  Absent: {s['absent']}",
                    (10, 42), cv2.FONT_HERSHEY_DUPLEX, 0.48, (39, 174, 96), 1)

    def register_student(self, student_id, full_name, num_photos=5):
        folder = os.path.join(KNOWN_FACES_DIR, f"{student_id}_{full_name.replace(' ', '_')}")
        os.makedirs(folder, exist_ok=True)
        cap = cv2.VideoCapture(CAMERA_INDEX)
        if not cap.isOpened():
            print("[ERROR] Cannot open camera")
            return 0
        print(f"[REGISTER] {full_name} — SPACE to capture, Q to quit")
        captured = 0
        while captured < num_photos:
            ret, frame = cap.read()
            if not ret:
                break
            small = cv2.resize(frame, (0, 0), fx=0.5, fy=0.5)
            rgb   = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)
            locs  = face_recognition.face_locations(rgb, model=MODEL)
            cv2.putText(frame, f"{full_name}  ({captured}/{num_photos})",
                        (10, 28), cv2.FONT_HERSHEY_DUPLEX, 0.6, (39, 174, 96), 1)
            cv2.putText(frame, "SPACE = capture  |  Q = quit",
                        (10, 52), cv2.FONT_HERSHEY_DUPLEX, 0.5, (150, 150, 150), 1)
            if locs:
                t, r, b, l = [v * 2 for v in locs[0]]
                cv2.rectangle(frame, (l, t), (r, b), (39, 174, 96), 2)
                cv2.putText(frame, "Face detected", (l, t - 8),
                            cv2.FONT_HERSHEY_DUPLEX, 0.45, (39, 174, 96), 1)
            cv2.imshow(f"Register: {full_name}", frame)
            key = cv2.waitKey(1) & 0xFF
            if key == ord(' ') and locs:
                path = os.path.join(folder, f"photo_{captured+1}.jpg")
                cv2.imwrite(path, frame)
                captured += 1
                print(f"  Saved photo {captured}/{num_photos}")
            elif key == ord('q'):
                break
        cap.release()
        cv2.destroyAllWindows()
        print(f"[REGISTER] Done — {captured} photos saved for {full_name}")
        return captured

