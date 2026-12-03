"""
Run once:  python download_audio.py
Myinstants se teeno awaaz audio/ folder me download karta hai.
Agar download fail ho to mp3 manually in naamo se audio/ me rakh do:
    audio/phone.mp3   -> "IAS ki taiyaari chhodh do"
    audio/sleep.mp3   -> "Uth jaa (no censor)"
    audio/face.mp3    -> "Babu koi nahi dekh raha, muh dikhao"
"""
import os, re, urllib.request

SOUNDS = {
    "phone": "https://www.myinstants.com/en/instant/ias-ki-taiyaari-chhodh-do-35059/",
    "sleep": "https://www.myinstants.com/en/instant/uth-jaa-no-censor-57562/",
    # "Babu koi nahi dekh raha muh dikhao" ka myinstants link yahan paste karo:
    "face": "",
}
HEADERS = {"User-Agent": "Mozilla/5.0"}
os.makedirs("audio", exist_ok=True)

def get(url):
    req = urllib.request.Request(url, headers=HEADERS)
    return urllib.request.urlopen(req, timeout=30).read()

for name, page in SOUNDS.items():
    out = os.path.join("audio", f"{name}.mp3")
    if os.path.exists(out):
        print(f"[skip] {out} already hai")
        continue
    if not page:
        print(f"[!] {name}: link nahi diya. Apni mp3 audio/{name}.mp3 naam se rakh do.")
        continue
    try:
        html = get(page).decode("utf-8", "ignore")
        m = re.search(r'(/media/sounds/[^"\'\s>]+\.mp3)', html)
        if not m:
            raise RuntimeError("mp3 link page me nahi mila")
        data = get("https://www.myinstants.com" + m.group(1))
        open(out, "wb").write(data)
        print(f"[ok] {out}")
    except Exception as e:
        print(f"[fail] {name}: {e}  -> manually audio/{name}.mp3 rakho")
