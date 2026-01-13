FROM python:3.11-slim

WORKDIR /app

# Install system dependencies if needed (e.g. ffmpeg if processing video locally, but here we use Gemini API)
# RUN apt-get update && apt-get install -y ffmpeg

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Run the worker
CMD ["celery", "-A", "worker", "worker", "--loglevel=info"]
