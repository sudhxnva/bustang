FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY pyproject.toml README.md ./
COPY bus_tracker ./bus_tracker

RUN pip install --no-cache-dir .

VOLUME ["/data"]

CMD ["python", "-m", "bus_tracker"]
