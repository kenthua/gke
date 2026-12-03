FROM python:3.11-slim AS build-env
WORKDIR /app
COPY . /app
RUN pip install --no-cache-dir --upgrade pip setuptools wheel \
    && pip install --no-cache-dir -r requirements.txt

FROM gcr.io/distroless/python3:nonroot
COPY --from=build-env /app /app
COPY --from=build-env /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
ENV PYTHONPATH=/usr/local/lib/python3.11/site-packages
WORKDIR /app
USER nonroot
CMD ["main.py"]

