FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
# Install torch first from CPU-only index
RUN pip install --no-cache-dir \
    --index-url https://download.pytorch.org/whl/cpu \
    torch==2.1.0
# Then install all other packages with PyPI index
RUN pip install --no-cache-dir \
    --extra-index-url https://pypi.org/simple \
    -r requirements.txt

# Copy application code
COPY . .

# Create cache directory for embeddings models
RUN mkdir -p /app/.cache/models && chmod 777 /app/.cache/models

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# Expose port
EXPOSE 8000

# Run the application
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
