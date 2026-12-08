import asyncio
import io
from flask import Flask, request, send_file
import edge_tts

app = Flask(__name__)

# Մաքուր հայերեն կանացի ձայն՝ մի փոքր բարձր և աշխույժ տոնով (Կոկոյի ոճով)
VOICE = "hy-AM-AnahitNeural"

async def generate_mp3(text):
    communicate = edge_tts.Communicate(text, VOICE, rate="+8%", pitch="+12Hz")
    mp3_fp = io.BytesIO()
    async for chunk in communicate.stream():
        if chunk["type"] == "audio":
            mp3_fp.write(chunk["data"])
    mp3_fp.seek(0)
    return mp3_fp

@app.route("/", methods=["GET"])
def home():
    return "Koko TTS Server is Running!", 200

@app.route("/tts", methods=["GET", "POST"])
def tts():
    text = request.args.get("text", "")
    if not text and request.is_json:
        text = request.json.get("text", "")
    if not text:
        return "No text", 400
    mp3_data = asyncio.run(generate_mp3(text))
    return send_file(mp3_data, mimetype="audio/mpeg")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
