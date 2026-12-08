FROM python:3.11-alpine
RUN R="dl-cdn.alpinelinux.org/alpine/edge/testing" && \
    apk add --no-cache ffmpeg && \
    apk add --no-cache --repository="http://$R" rhvoice rhvoice-voice-anna rhvoice-voice-tatev
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
CMD ["python", "app.py"]
