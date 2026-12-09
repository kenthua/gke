FROM python:3.15-slim

RUN apt-get update \
    && apt-get upgrade -y \
    && rm -rf /var/lib/apt/lists/* \
    && groupadd --gid 65532 nonroot \
    && useradd --uid 65532 --gid nonroot --no-create-home --shell /usr/sbin/nologin nonroot

WORKDIR /app
COPY --chown=nonroot:nonroot . /app

RUN pip install --no-cache-dir -r requirements.txt \
    && pip uninstall -y pip setuptools wheel

USER nonroot

CMD ["python3", "main.py"]
