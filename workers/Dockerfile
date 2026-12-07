# Production-Grade PDF Worker Dockerfile
FROM python:3.12-slim

# Prevent Python from writing .pyc files and enable unbuffered logging
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

WORKDIR /app

# Install System Dependencies for PDF & OCR
# - tesseract-ocr: Required for pytesseract
# - poppler-utils: Required for pdf2image
# - libgl1: Required for graphics processing
RUN apt-get update && apt-get install -y --no-install-recommends \
    tesseract-ocr \
    poppler-utils \
    libgl1 \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Copy only requirements first to leverage Docker cache
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy all worker source code
COPY . .

# Expose FastAPI default port
EXPOSE 8000

# Start the uvicorn server
# Using 0.0.0.0 to allow external connections (required by Railway/Render)
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
