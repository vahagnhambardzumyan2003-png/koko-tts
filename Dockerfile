FROM python:3.11-slim
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg curl && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
RUN H="huggingface.co" && P="davit312/piper-TTS-Armenian/resolve/main/v2" && \
    curl -L "https://$H/$P/hy_AM-gor-medium.onnx" -o /app/voice.onnx && \
    curl -L "https://$H/$P/hy_AM-gor-medium.onnx.json" -o /app/voice.onnx.json
COPY app.py .
CMD ["python", "app.py"]
