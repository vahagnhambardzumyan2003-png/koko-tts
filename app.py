import io
import json
import urllib.request
from flask import Flask, request, send_file

app = Flask(__name__)

def get_bing_token():
    auth_url = "https://" + "https://microsoft.com" + "/translate/auth"
    req = urllib.request.Request(auth_url, headers={
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36 Edg/131.0.0.0"
    })
    with urllib.request.urlopen(req, timeout=10) as resp:
        return resp.read().decode("utf-8")

def generate_anahit_mp3(text):
    token = get_bing_token()
    tts_url = "https://" + "api-edge.cognitive." + "microsofttranslator.com" + "/cognitiveservices/v1"
    
    # Անվտանգ մաքրում XML-ի համար
    safe_text = (text.replace("&", "&amp;")
                     .replace("<", "&lt;")
                     .replace(">", "&gt;")
                     .replace('"', "&quot;")
                     .replace("'", "&apos;"))

    ssml = (
        "<speak version='1.0' xml:lang='hy-AM'>"
        "<voice xml:lang='hy-AM' xml:gender='Female' name='hy-AM-AnahitNeural'>"
        f"<prosody rate='+6%' pitch='+10Hz'>{safe_text}</prosody>"
        "</voice></speak>"
    ).encode("utf-8")

    req = urllib.request.Request(tts_url, data=ssml, method="POST", headers={
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/ssml+xml",
        "X-Microsoft-OutputFormat": "audio-16khz-128kbitrate-mono-mp3",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36 Edg/131.0.0.0"
    })
    with urllib.request.urlopen(req, timeout=15) as resp:
        return io.BytesIO(resp.read())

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
        audio_fp = generate_anahit_mp3(text)
        audio_fp.seek(0)
        if audio_fp.getbuffer().nbytes > 200:
            return send_file(audio_fp, mimetype="audio/mpeg")
        return "Empty audio", 500
    except Exception as e:
        return str(e), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
