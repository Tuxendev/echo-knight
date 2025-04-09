# Use Alpine as base image with Python 3.13
FROM python:3.13-alpine

# Set environment variables
ENV PYTHONUNBUFFERED=1

# Set working directory
WORKDIR /app

# Copy the Python bot and the requirements file into the container
COPY . /app

# Install dependencies
RUN apk add --no-cache --update \
    build-base \
    libffi-dev \
    && pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

# Run the bot
CMD ["python", "echoknight.py"]