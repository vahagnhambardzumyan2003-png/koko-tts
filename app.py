import asyncio
import io
import traceback
import urllib.request
import urllib.parse
from flask import Flask, request, send_file
import edge_tts

app = Flask(__name__)

# Փորձում ենք երկու հայերեն ձայներն էլ՝ Անահիտ և Հայկ
VOICES = ["hy-AM-AnahitNeural", "hy-AM-HaykNeural"]

async def generate_edge_mp3(text, voice):
    communicate = edge_tts.Communicate(text, voice, rate="+6%", pitch="+10Hz")
    mp3_fp = io.BytesIO()
    async for chunk in communicate.stream():
        if chunk["type"] == "audio":
            mp3_fp.write(chunk["data"])
    mp3_fp.seek(0)
    return mp3_fp

def generate_google_hy_mp3(text):
    # Հայերենի պահեստային շարժիչ (100% աշխատում է հայերենով՝ առանց լիմիթի)
    mp3_fp = io.BytesIO()
    # Կիսում ենք 180 տառանոց մասերի, որ երկար նախադասություններն էլ ամբողջությամբ կարդա
    words = text.split(" ")
    chunks = []
    cur = ""
    for w in words:
        if len(cur) + len(w) + 1 <= 180:
            cur = (cur + " " + w).strip()
        else:
            if cur: chunks.append(cur)
            cur = w
    if cur: chunks.append(cur)

    for part in chunks:
        q = urllib.parse.quote(part)
        url = f"https://googleapis.com{q}&tl=hy&client=gtx"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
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

    edge_err = ""
    # 1. Նախ փորձում ենք Microsoft Edge Neural հայերեն ձայները
    for v in VOICES:
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            mp3_data = loop.run_until_complete(generate_edge_mp3(text, v))
            loop.close()
            if mp3_data.getbuffer().nbytes > 500:
                return send_file(mp3_data, mimetype="audio/mpeg")
        except Exception as e:
            edge_err = str(e)
            print(f"EdgeTTS ({v}) error:", traceback.format_exc())

    # 2. Եթե Microsoft-ը Render-ից ժամանակավոր արգելափակված է, միանգամից անցնում է Google հայերեն ձայնին
    try:
        fallback_fp = generate_google_hy_mp3(text)
        if fallback_fp.getbuffer().nbytes > 300:
            return send_file(fallback_fp, mimetype="audio/mpeg")
    except Exception as e2:
        return f"EdgeErr: {edge_err} | GoogleErr: {str(e2)}", 500

    return f"Empty audio | EdgeErr: {edge_err}", 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
