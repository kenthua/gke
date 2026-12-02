FROM python:3.15-slim

WORKDIR /actor

COPY requirements.txt /actor/requirements.txt
RUN pip install --no-cache-dir -r /actor/requirements.txt

COPY app/ /actor/app/
COPY server.py /actor/server.py

EXPOSE 8080

USER nobody

CMD ["python3", "/actor/server.py"]
