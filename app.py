import io
from flask import Flask, request, send_file
from rhvoice_wrapper import TTS

app = Flask(__name__)
tts_engine = TTS(threads=1)

@app.route("/", methods=["GET"])
def home():
    return "Koko RHVoice Armenian TTS is Running!", 200

@app.route("/tts", methods=["GET", "POST"])
def tts():
    text = request.args.get("text", "")
    if not text and request.is_json:
        data = request.get_json(silent=True) or {}
        text = data.get("text", "")
    if not text:
        return "No text", 400

    try:
        wav_data = tts_engine.get(text=text, format_="wav", voice="anna", sets={"rate": 1.05, "pitch": 1.15})
        return send_file(io.BytesIO(wav_data), mimetype="audio/wav")
    except Exception as e:
        return f"Error: {type(e).__name__} - {str(e)}", 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
