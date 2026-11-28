# ---------------------------------------------------------------------------
# Production-style image for the Learning Goals Tracker.
#
#   docker build -t <dockerhub-user>/learntrack:latest .
#
# It installs the pinned dependencies, collects static files (served by
# WhiteNoise) and runs the app with Gunicorn.
# ---------------------------------------------------------------------------
FROM python:3.13-slim

# Keep Python output unbuffered and skip .pyc files.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# Install dependencies first so this layer is cached when only source changes.
COPY requirements.txt .
RUN pip install -r requirements.txt

# Copy the rest of the project.
COPY . .

# Collect admin/static assets at build time.
RUN python manage.py collectstatic --noinput

EXPOSE 8000

# Apply migrations, then start Gunicorn (3 workers).
CMD ["sh", "-c", "python manage.py migrate --noinput && gunicorn core.wsgi:application --bind 0.0.0.0:8000 --workers 3 --timeout 60"]
