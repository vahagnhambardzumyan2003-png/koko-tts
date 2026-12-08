import io
import numpy as np
import soundfile as sf
import sherpa_onnx
from flask import Flask, request, send_file

app = Flask(__name__)

MODEL_DIR = "vits-mms-hye"

tts_config = sherpa_onnx.OfflineTtsConfig(
    model=sherpa_onnx.OfflineTtsModelConfig(
        vits=sherpa_onnx.OfflineTtsVitsModelConfig(
            model=f"{MODEL_DIR}/model.onnx",
            tokens=f"{MODEL_DIR}/tokens.txt",
        ),
        provider="cpu",
        num_threads=2,
    ),
    max_num_sentences=1,
)
tts_engine = sherpa_onnx.OfflineTts(tts_config)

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
        audio = tts_engine.generate(text, sid=0, speed=1.08)
        samples = np.array(audio.samples, dtype=np.float32)

        wav_fp = io.BytesIO()
        sf.write(wav_fp, samples, audio.sample_rate, format="WAV", subtype="PCM_16")
        wav_fp.seek(0)
        return send_file(wav_fp, mimetype="audio/wav")
    except Exception as e:
        return f"Error: {repr(e)}", 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
