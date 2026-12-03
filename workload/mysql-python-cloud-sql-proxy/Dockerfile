FROM python:3.11-alpine

RUN apk upgrade --no-cache \
    && apk add --no-cache mariadb-dev libc-dev gcc pkgconfig

WORKDIR /usr/src/app
COPY . /usr/src/app

RUN pip install --no-cache-dir -r requirements.txt \
    && pip uninstall -y pip setuptools wheel \
    && adduser -D appuser \
    && chown -R appuser:appuser /usr/src/app

USER appuser

EXPOSE 5000

CMD ["python", "application.py"]
