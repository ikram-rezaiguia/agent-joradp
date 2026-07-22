FROM python:3.11-slim

WORKDIR /app

# System dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install python packages
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt || true
RUN pip install --no-cache-dir fastapi uvicorn pydantic staticfiles

# Copy codebase
COPY . .

EXPOSE 8000

ENV PYTHONUNBUFFERED=1

CMD ["python3", "backend/main.py"]
