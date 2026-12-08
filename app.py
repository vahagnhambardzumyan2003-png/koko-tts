import asyncio
import io
import traceback
from flask import Flask, request, send_file
import edge_tts
from gtts import gTTS

app = Flask(__name__)

VOICE = "hy-AM-AnahitNeural"

async def generate_edge_mp3(text):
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
        data = request.get_json(silent=True) or {}
        text = data.get("text", "")
    if not text:
        return "No text", 400

    # 1. Նախ փորձում ենք բարձրորակ Edge TTS (AnahitNeural)
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        mp3_data = loop.run_until_complete(generate_edge_mp3(text))
        loop.close()
        if mp3_data.getbuffer().nbytes > 500:
            return send_file(mp3_data, mimetype="audio/mpeg")
    except Exception as e:
        print("EdgeTTS error:", traceback.format_exc())

    # 2. Եթե Microsoft-ը ժամանակավոր սխալ տա, միանգամից անցնում է gTTS-ի
    try:
        fallback_fp = io.BytesIO()
        tts_fallback = gTTS(text=text, lang="hy")
        tts_fallback.write_to_fp(fallback_fp)
        fallback_fp.seek(0)
        return send_file(fallback_fp, mimetype="audio/mpeg")
    except Exception as e2:
        return str(e2), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
