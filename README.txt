SMART STUDY MONITOR  -  Created by Pawan
Instagram: coder_1824

KYA KARTA HAI
 1. Haath me phone aate hi  -> "IAS ki taiyaari chhodh do" audio bajta hai
 2. Aankhen band / soya      -> "Uth jaa" audio bajta hai
 3. Face chhupaya            -> "Babu koi nahi dekh raha, muh dikhao" audio

SETUP (Python 3.10 / 3.11 best hai)
 1. python -m venv .venv
    .venv\Scripts\activate          (Windows)   |  source .venv/bin/activate (Mac/Linux)
 2. pip install -r requirements.txt
 3. python download_audio.py        (internet chahiye, 2 audio utar jayenge)
 4. Teesri audio ("Babu koi nahi dekh raha muh dikhao"):
      - myinstants par us sound ka page kholo, link copy karo,
        download_audio.py me SOUNDS["face"] = "link" me paste karo, dobara chalao
      - ya apni mp3 ko  audio/face.mp3  naam se rakh do
 5. python monitor.py               (band karne ke liye Q ya ESC)

TUNING (monitor.py ke upar SETTINGS)
 EAR_THRESHOLD  - aankh band detect nahi ho rahi to 0.23-0.25 karo
 SLEEP_SECONDS  - kitni der aankh band to "soya"
 NO_FACE_SECONDS, PHONE_SECONDS, REPEAT_SECONDS bhi badal sakte ho

NOTE: pehli baar chalane par yolov8n.pt model khud download hoga.
## Developer

**Pawan Kumar**  
B.Tech CSE Student | Galgotias University

- LinkedIn: https://www.linkedin.com/in/pawan-kumar-a09062437/
- GitHub: https://github.com/pawan1824

Built with Python, OpenCV, MediaPipe and YOLO.

