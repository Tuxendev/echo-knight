# Use Python 3.13 (or the latest available Python version image)
FROM --platform=linux/amd64 python:3.13-slim-bookworm as build

# Set the working directory in the container
WORKDIR /app

# Copy the current directory contents into the container at /app
# This will exclude the lavalink folder due to the .dockerignore
COPY . /app/

# Install the dependencies specified in requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Run the bot when the container starts
CMD ["python", "echoknight.py"]