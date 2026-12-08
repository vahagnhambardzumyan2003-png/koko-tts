import io
import subprocess
from flask import Flask, request, send_file

app = Flask(__name__)

@app.route("/", methods=["GET"])
def home():
    return "Koko Anna Armenian MP3 TTS is Running!", 200

@app.route("/tts", methods=["GET", "POST"])
def tts():
    text = request.args.get("text", "")
    if not text and request.is_json:
        data = request.get_json(silent=True) or {}
        text = data.get("text", "")
    if not text:
        return "No text", 400

    try:
        # 1. RHVoice հայերեն կանացի ձայն (anna կամ tatev)
        p1 = subprocess.Popen(
            ["RHVoice-test", "-p", "anna", "-r", "1.05", "-t", "1.12", "-o", "/dev/stdout"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        # 2. Վերածում ենք ճիշտ ElevenLabs-ի ֆորմատի (44100Hz, 128kbps MP3)՝ առանց խզման
        p2 = subprocess.Popen(
            ["ffmpeg", "-i", "pipe:0", "-ar", "44100", "-ac", "1", "-b:a", "128k", "-f", "mp3", "pipe:1"],
            stdin=p1.stdout,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        p1.stdin.write(text.encode("utf-8"))
        p1.stdin.close()
        p1.stdout.close()

        mp3_bytes, err2 = p2.communicate(timeout=15)
        if p2.returncode == 0 and len(mp3_bytes) > 200:
            return send_file(io.BytesIO(mp3_bytes), mimetype="audio/mpeg")
        return f"TTS error: {err2.decode('utf-8', errors='ignore')}", 500
    except Exception as e:
        return f"Error: {type(e).__name__} - {str(e)}", 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
