import io
import os
import urllib.request
import numpy as np
import soundfile as sf
import sherpa_onnx
from flask import Flask, request, send_file

app = Flask(__name__)

MODEL_FILE = "/tmp/model.onnx"
TOKENS_FILE = "/tmp/tokens.txt"
tts_engine = None

def init_tts():
    global tts_engine
    if tts_engine is not None:
        return tts_engine

    # Ճշգրիտ պահոցի ուղին՝ բաժանված մասերի, որ չկտրվի
    host = "https://" + "huggingface.co"
    repo = "/csukuangfj/vits-mms-hye/resolve/main"

    if not os.path.exists(MODEL_FILE):
        urllib.request.urlretrieve(host + repo + "/model.onnx", MODEL_FILE)
    if not os.path.exists(TOKENS_FILE):
        urllib.request.urlretrieve(host + repo + "/tokens.txt", TOKENS_FILE)

    tts_config = sherpa_onnx.OfflineTtsConfig(
        model=sherpa_onnx.OfflineTtsModelConfig(
            vits=sherpa_onnx.OfflineTtsVitsModelConfig(
                model=MODEL_FILE,
                tokens=TOKENS_FILE,
            ),
            provider="cpu",
            num_threads=2,
        ),
        max_num_sentences=1,
    )
    tts_engine = sherpa_onnx.OfflineTts(tts_config)
    return tts_engine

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
        engine = init_tts()
        audio = engine.generate(text, sid=0, speed=1.08)
        samples = np.array(audio.samples, dtype=np.float32)

        wav_fp = io.BytesIO()
        sf.write(wav_fp, samples, audio.sample_rate, format="WAV", subtype="PCM_16")
        wav_fp.seek(0)
        return send_file(wav_fp, mimetype="audio/wav")
    except Exception as e:
        return f"Error: {type(e).__name__} - {str(e)}", 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
