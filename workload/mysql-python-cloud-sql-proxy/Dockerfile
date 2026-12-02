FROM python:3-alpine

RUN apk add --update mariadb-dev libc-dev gcc pkgconfig

RUN mkdir -p /usr/src/app
WORKDIR /usr/src/app
COPY . /usr/src/app

RUN pip install -r requirements.txt

EXPOSE 5000

USER nobody

CMD [ "python","application.py"]
