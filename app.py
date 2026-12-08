import io
import subprocess
from flask import Flask, request, send_file

app = Flask(__name__)

@app.route("/", methods=["GET"])
def home():
    return "Koko Human Armenian TTS is Running!", 200

@app.route("/tts", methods=["GET", "POST"])
def tts():
    text = request.args.get("text", "")
    if not text and request.is_json:
        data = request.get_json(silent=True) or {}
        text = data.get("text", "")
    if not text:
        return "No text", 400

    try:
        # 1. Piper նեյրոնային մարդկային հայերեն ձայն
        p1 = subprocess.Popen(
            ["piper", "--model", "/app/voice.onnx", "--output_raw"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        # 2. Բարձրացնում ենք տոնը (նուրբ կանացի ձայն) և դարձնում 44100Hz MP3
        p2 = subprocess.Popen(
            [
                "ffmpeg", "-f", "s16le", "-ar", "22050", "-ac", "1", "-i", "pipe:0",
                "-af", "asetrate=22050*1.24,aresample=44100,atempo=0.84,lowpass=f=6500",
                "-b:a", "128k", "-f", "mp3", "pipe:1"
            ],
            stdin=p1.stdout,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        p1.stdin.write(text.encode("utf-8"))
        p1.stdin.close()
        p1.stdout.close()

        mp3_bytes, err2 = p2.communicate(timeout=20)
        if p2.returncode == 0 and len(mp3_bytes) > 200:
            return send_file(io.BytesIO(mp3_bytes), mimetype="audio/mpeg")
        return f"TTS error: {err2.decode('utf-8', errors='ignore')}", 500
    except Exception as e:
        return f"Error: {type(e).__name__} - {str(e)}", 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
