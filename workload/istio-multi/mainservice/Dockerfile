FROM python:3.15-slim

WORKDIR /app

COPY requirements.txt /app/requirements.txt
RUN apt-get update \
    && apt-get upgrade -y --no-install-recommends \
    && rm -rf /var/lib/apt/lists/* \
    && pip install --no-cache-dir -r /app/requirements.txt \
    && pip uninstall -y pip setuptools wheel

COPY . /app

RUN useradd --uid 65532 --create-home nonroot && chown -R nonroot:nonroot /app
USER nonroot

CMD ["python3", "main.py"]

