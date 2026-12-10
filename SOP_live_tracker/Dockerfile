# Pulse SOP live tracker. Build from this folder:
#   docker build -t sop-live-tracker .
#   docker run -d --name sop-live-tracker -p 8090:8090 --env-file .env -v sop_tracker_data:/data sop-live-tracker
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 \
    SOP_TRACKER_DATA_DIR=/data SOP_TRACKER_HOST=0.0.0.0 SOP_TRACKER_PORT=8090 \
    SOP_TRACKER_ENV_FILE=/app/.env

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd -r -u 10001 tracker && mkdir -p /data && chown tracker /data
COPY service ./service
COPY sop_engine ./sop_engine
COPY web ./web
COPY tests ./tests

USER tracker
VOLUME ["/data"]
EXPOSE 8090
HEALTHCHECK --interval=30s --timeout=5s --start-period=60s --retries=3 \
  CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8090/healthz', timeout=4).status == 200 else 1)"
CMD ["python", "-m", "service"]
