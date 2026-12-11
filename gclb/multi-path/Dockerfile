FROM python:3.15-alpine

WORKDIR /app

COPY app.py requirements.txt ./

RUN apk upgrade --no-cache \
    && pip install --no-cache-dir -r requirements.txt \
    && pip uninstall -y pip setuptools wheel \
    && adduser -D appuser \
    && chown -R appuser:appuser /app

USER appuser

CMD ["python", "./app.py"]