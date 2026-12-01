# ============================================================
# Dockerfile for the Student Management API
# ------------------------------------------------------------
# This is the "recipe" Docker follows to pack our app into an
# image: a box with our code, Python and all the packages it
# needs, so it runs the same on any computer.
# Jenkins runs "docker build" with this file in stage 3.
# ============================================================

# Start from an official, small image that already has Python 3.12
FROM python:3.12-slim

# All the next commands work inside the /app folder of the image
WORKDIR /app

# Copy the list of packages first. Docker caches each step, so if
# requirements.txt has not changed, the slow install below is reused.
COPY requirements.txt .

# Install the packages (FastAPI, Uvicorn, Pytest, httpx).
# --no-cache-dir keeps the image smaller.
RUN pip install --no-cache-dir -r requirements.txt

# Copy our application code into the image
COPY app/ ./app/

# Document that the app listens on port 8000
EXPOSE 8000

# The command that runs when a container starts from this image:
# start the Uvicorn web server with our FastAPI app on port 8000.
# --host 0.0.0.0 lets connections come in from outside the container.
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
