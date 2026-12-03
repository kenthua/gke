FROM python:3.15-slim

WORKDIR /actor

COPY requirements.txt /actor/requirements.txt
RUN apt-get update \
    && apt-get upgrade -y --no-install-recommends \
    && rm -rf /var/lib/apt/lists/* \
    && pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r /actor/requirements.txt

COPY app/ /actor/app/
COPY server.py /actor/server.py

RUN useradd --create-home appuser && chown -R appuser:appuser /actor
USER appuser

EXPOSE 8080

CMD ["python3", "/actor/server.py"]
