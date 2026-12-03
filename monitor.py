"""
Smart Study Monitor
 - Haath me phone aaya  -> "IAS ki taiyaari chhodh do" audio
 - Aankhen band / soya  -> "Uth jaa" audio
 - Face chhupaya        -> "Babu koi nahi dekh raha, muh dikhao" audio
Quit: Q ya ESC dabao.
"""
import os, time
import cv2
import numpy as np
import pygame
import mediapipe as mp
from ultralytics import YOLO

# ---------------- SETTINGS ----------------
CAMERA_INDEX      = 0
EAR_THRESHOLD     = 0.21   # isse kam = aankh band
SLEEP_SECONDS     = 1.5    # itni der aankh band => soya
NO_FACE_SECONDS   = 1.0    # itni der face nahi dikha => chhupaya
PHONE_SECONDS     = 0.4    # itni der phone dikha => phone uthaya
PHONE_CONF        = 0.40
REPEAT_SECONDS    = 4.0    # state chalta rahe to audio dobara kitni der baad
PHONE_CLASS_ID    = 67     # COCO: cell phone
# ------------------------------------------

AUDIO = {
    "phone": "audio/phone.mp3",
    "sleep": "audio/sleep.mp3",
    "face":  "audio/face.mp3",
}
TEXT = {
    "phone": ("PUT THE PHONE AWAY!", (0, 165, 255)),   # orange (BGR)
    "sleep": ("WAKE UP & STUDY!",    (0, 0, 220)),     # red
    "face":  ("DONT COVER YOUR FACE!", (0, 0, 220)),
}

pygame.mixer.init()

def make_beep():
    sr = 22050
    t = np.linspace(0, 0.6, int(sr * 0.6), False)
    wave = (np.sin(2 * np.pi * 880 * t) * 12000).astype(np.int16)
    return pygame.mixer.Sound(buffer=np.column_stack([wave, wave]).tobytes()) \
        if pygame.mixer.get_init()[2] == 2 else pygame.mixer.Sound(buffer=wave.tobytes())

sounds = {}
for k, p in AUDIO.items():
    if os.path.exists(p):
        sounds[k] = pygame.mixer.Sound(p)
    else:
        print(f"[!] {p} nahi mila -> beep use hoga. python download_audio.py chalao.")
        sounds[k] = make_beep()

channel = pygame.mixer.Channel(0)
last_played = {"phone": 0, "sleep": 0, "face": 0}

def play(state):
    now = time.time()
    if channel.get_busy():
        return
    if now - last_played[state] >= REPEAT_SECONDS:
        channel.play(sounds[state])
        last_played[state] = now

# Eye landmarks (MediaPipe FaceMesh)
L_EYE = [362, 385, 387, 263, 373, 380]
R_EYE = [33, 160, 158, 133, 153, 144]

def ear(pts, idx):
    p = [pts[i] for i in idx]
    v1 = np.linalg.norm(p[1] - p[5])
    v2 = np.linalg.norm(p[2] - p[4])
    h = np.linalg.norm(p[0] - p[3])
    return (v1 + v2) / (2.0 * h + 1e-6)

face_mesh = mp.solutions.face_mesh.FaceMesh(
    max_num_faces=1, refine_landmarks=True,
    min_detection_confidence=0.5, min_tracking_confidence=0.5)
yolo = YOLO("yolov8n.pt")   # pehli baar khud download hoga (internet chahiye)

cap = cv2.VideoCapture(CAMERA_INDEX)
t_eyes_closed = t_no_face = t_phone = None
frame_i = 0
phone_now = False

def banner(img, text, color):
    h, w = img.shape[:2]
    (tw, th), _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_DUPLEX, 0.9, 2)
    cv2.rectangle(img, (15, 15), (15 + tw + 24, 15 + th + 24), color, -1)
    cv2.putText(img, text, (27, 15 + th + 10), cv2.FONT_HERSHEY_DUPLEX,
                0.9, (255, 255, 255), 2, cv2.LINE_AA)

while True:
    ok, frame = cap.read()
    if not ok:
        break
    frame = cv2.flip(frame, 1)
    h, w = frame.shape[:2]
    now = time.time()
    frame_i += 1

    # ---- phone detection (har 3rd frame, speed ke liye) ----
    if frame_i % 3 == 0:
        res = yolo(frame, verbose=False, conf=PHONE_CONF, classes=[PHONE_CLASS_ID])[0]
        phone_now = len(res.boxes) > 0
        for b in res.boxes:
            x1, y1, x2, y2 = map(int, b.xyxy[0])
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 165, 255), 2)
    if phone_now:
        t_phone = t_phone or now
    else:
        t_phone = None

    # ---- face / eyes ----
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    out = face_mesh.process(rgb)
    state = None

    if out.multi_face_landmarks:
        t_no_face = None
        lm = out.multi_face_landmarks[0].landmark
        pts = np.array([[p.x * w, p.y * h] for p in lm])
        avg = (ear(pts, L_EYE) + ear(pts, R_EYE)) / 2
        if avg < EAR_THRESHOLD:
            t_eyes_closed = t_eyes_closed or now
        else:
            t_eyes_closed = None
        cv2.putText(frame, f"EAR {avg:.2f}", (15, h - 15),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    else:
        t_eyes_closed = None
        t_no_face = t_no_face or now

    # ---- priority: phone > sleep > face hidden ----
    if t_phone and now - t_phone >= PHONE_SECONDS:
        state = "phone"
    elif t_eyes_closed and now - t_eyes_closed >= SLEEP_SECONDS:
        state = "sleep"
    elif t_no_face and now - t_no_face >= NO_FACE_SECONDS:
        state = "face"

    if state:
        text, color = TEXT[state]
        banner(frame, text, color)
        play(state)
    else:
        if channel.get_busy():
            channel.stop()

    cv2.imshow("Smart Study Monitor", frame)
    k = cv2.waitKey(1) & 0xFF
    if k in (27, ord("q")):
        break

cap.release()
cv2.destroyAllWindows()
