FROM python:3.13-slim

# Set working directory
WORKDIR /app

# Set DB path early for reuse in build & runtime
ENV DATABASE_PATH=/app/db/cancel_log.db

# --- Install system-level deps (sqlite3) early ---
RUN apt-get update && apt-get install -y sqlite3 && rm -rf /var/lib/apt/lists/*

# --- Copy and install Python dependencies first to cache ---
COPY ./cancel_detector/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# --- Copy source code and DB schema last ---
COPY ./shared /app/shared
COPY ./cancel_detector/cancel_detector.py .
COPY ./cancel_detector/schema.sql .

# --- Setup SQLite DB directory and initialize schema ---
RUN mkdir -p /app/db \
    && sqlite3 "$DATABASE_PATH" < /app/schema.sql

# Expose metrics port
EXPOSE 8000

# Default CMD
CMD ["python", "cancel_detector.py"]
