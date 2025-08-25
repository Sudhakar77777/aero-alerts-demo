FROM python:3.13-slim

WORKDIR /app

# --- Set env early ---
ENV DATABASE_PATH=/app/db/customer_inventory.db

# --- Install system-level dependencies early (to cache pip layer too) ---
RUN apt-get update && apt-get install -y sqlite3 && rm -rf /var/lib/apt/lists/*

# --- Copy and install Python dependencies separately ---
COPY customer_inventory/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# --- Copy application code AFTER dependencies (avoid cache busting pip) ---
COPY ./shared /app/shared
COPY customer_inventory/app ./app
COPY customer_inventory/schema.sql .
RUN mkdir -p /app/db

# --- Initialize database schema (done only at image build time) ---
RUN sqlite3 /app/db/customer_inventory.db < /app/schema.sql

# --- Entrypoint ---
# CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
CMD ["python", "app/run.py"]