# Builds the container for the backend API.
# Starts from an official small Python image, installs our
# dependencies, then copies our code in.

FROM python:3.12-slim

WORKDIR /code

# Install dependencies first (Docker caches this layer, so
# rebuilds are fast unless requirements.txt changes).
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy in the application code and the database schema.
COPY app/ app/
COPY db/ db/

# Default command (docker-compose overrides this to add --reload).
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
