import io
import subprocess
from flask import Flask, request, send_file

app = Flask(__name__)

@app.route("/", methods=["GET"])
def home():
    return "Koko Armenian TTS Server is Running!", 200

@app.route("/tts", methods=["GET", "POST"])
def tts():
    text = request.args.get("text", "")
    if not text and request.is_json:
        data = request.get_json(silent=True) or {}
        text = data.get("text", "")
    if not text:
        return "No text", 400

    # 1. Նախ փորձում ենք RHVoice (anna կամ tatev)
    for voice in ["anna", "tatev"]:
        try:
            cmd = ["RHVoice-test", "-p", voice, "-r", "1.05", "-t", "1.15", "-o", "/dev/stdout"]
            proc = subprocess.run(cmd, input=text.encode("utf-8"), stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=15)
            if proc.returncode == 0 and len(proc.stdout) > 200:
                return send_file(io.BytesIO(proc.stdout), mimetype="audio/wav")
        except Exception:
            pass

    # 2. Եթե RHVoice ձայն չկա, միանգամից անցնում է espeak-ng հայերենին (կանացի տոնով՝ hy+f3)
    try:
        cmd = ["espeak-ng", "-v", "hy+f3", "-s", "155", "-p", "65", "--stdout", text]
        proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=15)
        if proc.returncode == 0 and len(proc.stdout) > 200:
            return send_file(io.BytesIO(proc.stdout), mimetype="audio/wav")
        return f"TTS Error: {proc.stderr.decode('utf-8', errors='ignore')}", 500
    except Exception as e:
        return f"Error: {type(e).__name__} - {str(e)}", 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
