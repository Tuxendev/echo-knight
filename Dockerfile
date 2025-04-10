# Use Python 3.11 to avoid potential issues with 3.13
FROM python:3.13-bookworm

# Set the working directory in the container
WORKDIR /app

# Copy the current directory contents into the container at /app
COPY . /app/

# Install the dependencies specified in requirements.txt
RUN pip install --upgrade pip && pip install --no-cache-dir -r requirements.txt

# Ensure the bot script has executable permissions
RUN chmod +x /app/echoknight.py

# Run the bot when the container starts
CMD ["python", "echoknight.py"]