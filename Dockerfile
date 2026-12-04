# Base image: a small official Python image
FROM python:3.13-slim

# Folder inside the container where the app lives
WORKDIR /app

# Install dependencies first (cached unless requirements.txt changes)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the application code
COPY app/ .

# The database and uploaded CVs are stored here (mounted as a volume)
ENV DATA_DIR=/app/data
RUN mkdir -p /app/data

# The port the app listens on inside the container
EXPOSE 5000

# Start the app with a production web server
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "app:app"]
