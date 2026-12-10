FROM python:3.7.0-slim@sha256:9d7187226f875b77adb835036936f93718174638132adcdfa1629844a4f26fa2
COPY src /app/src
ENV PYTHONPATH=/app/src
USER nobody
CMD ["python", "-c", "print(1)"]
