FROM python:3.11-alpine

WORKDIR /app

COPY app.py requirements.txt ./

RUN pip install --no-cache-dir -r requirements.txt \
    && adduser -D appuser \
    && chown -R appuser:appuser /app

USER appuser

CMD ["python", "./app.py"]