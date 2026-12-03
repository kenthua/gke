FROM python:3.11-alpine

RUN apk upgrade --no-cache \
    && apk add --no-cache mariadb-dev libc-dev gcc pkgconfig

WORKDIR /usr/src/app
COPY . /usr/src/app

RUN pip install --no-cache-dir --upgrade pip setuptools wheel \
    && pip install --no-cache-dir -r requirements.txt \
    && adduser -D appuser \
    && chown -R appuser:appuser /usr/src/app

USER appuser

EXPOSE 5000

CMD ["python", "application.py"]
