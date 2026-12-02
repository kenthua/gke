FROM python:3-alpine

ADD app.py \
    requirements.txt /

RUN pip install -r requirements.txt

USER nobody

CMD ["python", "./app.py"]