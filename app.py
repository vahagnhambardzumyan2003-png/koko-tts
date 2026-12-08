import io
import urllib.request
import urllib.parse
from flask import Flask, request, send_file

app = Flask(__name__)

def generate_google_hy_mp3(text):
    mp3_fp = io.BytesIO()
    words = text.split()
    chunks = []
    cur = ""
    for w in words:
        if len(cur) + len(w) + 1 <= 170:
            cur = (cur + " " + w).strip()
        else:
            if cur:
                chunks.append(cur)
            cur = w
    if cur:
        chunks.append(cur)

    # Կառուցում ենք հղումը մաս-մաս, որպեսզի copy-paste անելիս չկտրվի
    host = "https://" + "translate." + "googleapis.com"
    path = "/translate_tts"

    for part in chunks:
        params = urllib.parse.urlencode({
            "ie": "UTF-8",
            "q": part,
            "tl": "hy",
               "client": "gtx"
        })
        full_url = f"{host}{path}?{params}"
        req = urllib.request.Request(full_url, headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        })
        with urllib.request.urlopen(req, timeout=10) as resp:
            mp3_fp.write(resp.read())

    mp3_fp.seek(0)
    return mp3_fp

@app.route("/", methods=["GET"])
def home():
    return "Koko TTS Server is Running!", 200

@app.route("/tts", methods=["GET", "POST"])
def tts():
    text = request.args.get("text", "")
    if not text and request.is_json:
        data = request.get_json(silent=True) or {}
        text = data.get("text", "")
    if not text:
        return "No text", 400

    try:
        audio_fp = generate_google_hy_mp3(text)
        if audio_fp.getbuffer().nbytes > 200:
            return send_file(audio_fp, mimetype="audio/mpeg")
        return "Empty audio", 500
    except Exception as e:
        return str(e), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
