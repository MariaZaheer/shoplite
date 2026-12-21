FROM python:3.12-slim

WORKDIR /app
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 HOME=/tmp

# Requirements pehle copy: code badle to dependencies cache se aati hain
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Root ke baghair chalao
RUN useradd --uid 10001 --no-create-home appuser
USER 10001

ARG APP_VERSION=dev
ENV APP_VERSION=$APP_VERSION
LABEL project=shoplite

EXPOSE 5002
# 1 worker: Prometheus metrics ek hi process mein rahen. Zyada load ke liye pods barhte hain.
CMD ["gunicorn", "--bind", "0.0.0.0:5002", "--workers", "1", "--threads", "8", "--timeout", "90", "app:create_app()"]
