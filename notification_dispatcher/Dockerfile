# Step 1: Use a Python base image
FROM python:3.13-slim

# Step 2: Set a working directory inside the container
WORKDIR /app

# --- Set environment variables ---
ENV DATABASE_PATH=/app/db/notification_log.db

# --- Install system-level dependencies early (to cache pip layer too) ---
RUN apt-get update && apt-get install -y sqlite3 && rm -rf /var/lib/apt/lists/*

# --- Copy and install Python dependencies separately ---
COPY notification_dispatcher/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# --- Copy application code AFTER dependencies (avoid cache busting pip) ---
COPY ./shared /app/shared
COPY notification_dispatcher/. .

# --- Initialize database schema (done only at image build time) ---
RUN sqlite3 /app/db/notification_log.db < /app/schema.sql

# --- Ensure the logs folder exists and permissions are correct ---
RUN mkdir -p /app/logs

# --- Entrypoint ---
CMD ["python", "main.py"]