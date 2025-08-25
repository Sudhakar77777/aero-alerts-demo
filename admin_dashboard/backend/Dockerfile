# Step 1: Use a Python base image
FROM python:3.13-slim

# Step 2: Set a working directory inside the container
WORKDIR /app

# Step 3: Set environment variables to make sure Python can find the modules
ENV PYTHONPATH=/app

# Step 4: Copy only the dependencies first (for better cache utilization)
COPY admin_dashboard/backend/requirements.txt /app/requirements.txt

# Install dependencies (assuming you have a requirements.txt)
RUN pip install -r /app/requirements.txt

# Step 5: Copy application code into the container (after installing dependencies)
COPY ./shared /app/shared
COPY admin_dashboard/backend/ /app/

# Step 6: Define the entrypoint to run the application
# CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
CMD ["python", "run.py"]