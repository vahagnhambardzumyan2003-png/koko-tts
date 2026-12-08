import io
import os
import subprocess
from flask import Flask, request, send_file

app = Flask(__name__)

MODEL_PATH = "/app/voice.onnx"

def ensure_model():
    # Եթե մոդելը դատարկ է կամ 1MB-ից փոքր է (այսինքն՝ 404 HTML է քաշվել), քաշում ենք պաշտոնական Piper-ից
    if not os.path.exists(MODEL_PATH) or os.path.getsize(MODEL_PATH) < 1000000:
        subprocess.run(["python3", "-m", "piper.download_voices", "hy_AM-gor-medium"], cwd="/app")
        for f in os.listdir("/app"):
            if f.endswith(".onnx") and f != "voice.onnx":
                os.replace(f"/app/{f}", MODEL_PATH)
            elif f.endswith(".onnx.json") and f != "voice.onnx.json":
                os.replace(f"/app/{f}", f"{MODEL_PATH}.json")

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
        ensure_model()

        # 1. Նախ ստանում ենք մաքուր ձայնը Piper-ից
        p1 = subprocess.run(
            ["piper", "--model", MODEL_PATH, "--output_raw"],
            input=text.encode("utf-8"),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=25
        )
        if p1.returncode != 0 or len(p1.stdout) < 200:
            return f"Piper error: {p1.stderr.decode('utf-8', errors='ignore')}", 500

        # 2. Բարձրացնում ենք տոնը (նուրբ կանացի ձայն) և դարձնում 44100Hz MP3
        p2 = subprocess.run(
            [
                "ffmpeg", "-f", "s16le", "-ar", "22050", "-ac", "1", "-i", "pipe:0",
                "-af", "asetrate=22050*1.28,aresample=44100,atempo=0.81,equalizer=f=300:t=q:w=1.5:g=-6,equalizer=f=2800:t=q:w=2:g=4,lowpass=f=7500",
                "-b:a", "128k", "-f", "mp3", "pipe:1"
            ],
            input=p1.stdout,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=20
        )
        if p2.returncode == 0 and len(p2.stdout) > 200:
            return send_file(io.BytesIO(p2.stdout), mimetype="audio/mpeg")
        return f"FFmpeg error: {p2.stderr.decode('utf-8', errors='ignore')}", 500
    except Exception as e:
        return f"Error: {type(e).__name__} - {str(e)}", 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
