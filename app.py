import gradio as gr
import cv2
import numpy as np
import mediapipe as mp
from ultralytics import YOLO
import os

# Models load karein
yolo_model = YOLO("yolov8n.pt")
from mediapipe.python.solutions import face_mesh as mp_face_mesh
face_mesh = mp_face_mesh.FaceMesh(refine_landmarks=True, max_num_faces=1)

# Audio files ke paths (aapke audio/ folder se)
PHONE_AUDIO = "audio/phone.mp3" if os.path.exists("audio/phone.mp3") else None
SLEEP_AUDIO = "audio/sleep.mp3" if os.path.exists("audio/sleep.mp3") else None
FACE_AUDIO = "audio/face.mp3" if os.path.exists("audio/face.mp3") else None

LEFT_EYE = [362, 385, 387, 263, 373, 380]
RIGHT_EYE = [33, 160, 158, 133, 153, 144]

def get_ear(landmarks, eye_indices, w, h):
    pts = np.array([(landmarks[i].x * w, landmarks[i].y * h) for i in eye_indices])
    v1 = np.linalg.norm(pts[1] - pts[5])
    v2 = np.linalg.norm(pts[2] - pts[4])
    h_dist = np.linalg.norm(pts[0] - pts[3])
    return (v1 + v2) / (2.0 * h_dist)

def monitor_frame(frame):
    if frame is None:
        return None, "Camera start karein...", None

    h, w, _ = frame.shape
    status = "Padhai chalu hai! Keep going..."
    alert_audio = None

    # 1. Phone Detection (YOLOv8 - class 67 is cell phone)
    results = yolo_model(frame, verbose=False)[0]
    phone_detected = False
    for box in results.boxes:
        if int(box.cls[0]) == 67 and float(box.conf[0]) > 0.45:
            phone_detected = True
            x1, y1, x2, y2 = map(int, box.xyxy[0])
            cv2.rectangle(frame, (x1, y1), (x2, y2), (255, 0, 0), 3)
            cv2.putText(frame, "PHONE DETECTED!", (x1, y1 - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 0, 0), 2)

    # 2. Face & Eye Detection (MediaPipe)
    face_results = face_mesh.process(frame)

    if phone_detected:
        status = "Haath me phone! IAS ki taiyaari chhodh do!"
        alert_audio = PHONE_AUDIO
    elif not face_results.multi_face_landmarks:
        status = "Face nahi dikh raha! Babu koi nahi dekh raha, muh dikhao!"
        alert_audio = FACE_AUDIO
    else:
        landmarks = face_results.multi_face_landmarks[0].landmark
        left_ear = get_ear(landmarks, LEFT_EYE, w, h)
        right_ear = get_ear(landmarks, RIGHT_EYE, w, h)
        avg_ear = (left_ear + right_ear) / 2.0

        if avg_ear < 0.22:
            status = "Aankhen band! Uth jaa!"
            alert_audio = SLEEP_AUDIO

    return frame, status, alert_audio

with gr.Blocks(title="Smart Study Monitor") as demo:
    gr.Markdown("# Smart Study Monitor\nApna webcam allow karein aur padhai shuru karein!")
    
    with gr.Row():
        cam_input = gr.Image(sources=["webcam"], streaming=True, label="Aapka Camera")
        cam_output = gr.Image(label="Live Monitoring")
    
    status_box = gr.Textbox(label="Current Status", interactive=False)
    audio_player = gr.Audio(label="Alert Sound", autoplay=True, visible=True)

    cam_input.stream(
        fn=monitor_frame,
        inputs=[cam_input],
        outputs=[cam_output, status_box, audio_player],
        stream_every=0.5
    )

demo.launch()
