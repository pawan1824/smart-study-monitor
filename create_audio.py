
import os
from gtts import gTTS

os.makedirs("audio", exist_ok=True)

sounds = {
    "phone": "आईएएस की तैयारी छोड़ दो।",
    "sleep": "उठ जा!",
    "face": "बाबू, कोई नहीं देख रहा, मुँह दिखाओ।"
}

for name, text in sounds.items():
    path = os.path.join("audio", f"{name}.mp3")

    print(f"Audio bana raha hai: {name}.mp3")
    tts = gTTS(text=text, lang="hi")
    tts.save(path)

    print(f"Saved: {path}")

print("\nTeeno Hindi audio files ready hain!")
