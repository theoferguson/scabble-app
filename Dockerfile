FROM python:3.13-slim

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Set work directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy project
COPY . .

# Collect static files
RUN python manage.py collectstatic --noinput

# Create cache table (will be idempotent)
RUN python manage.py createcachetable || true

# Expose port
EXPOSE 8000

# Run migrations and start gunicorn
CMD python manage.py migrate --noinput && \
    python manage.py createcachetable --noinput || true && \
    gunicorn --bind 0.0.0.0:8000 --workers 2 --timeout 60 scabble.wsgi:application
