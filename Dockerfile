# Use an official, lightweight Python runtime as a parent image
FROM python:3.12-slim

# Set environment variables to optimize Python execution
# PYTHONDONTWRITEBYTECODE: Prevents Python from writing .pyc files to disk
# PYTHONUNBUFFERED: Ensures Python output (stdout/stderr) is sent straight to terminal/logs without buffering
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Set the working directory in the container
WORKDIR /app

# Install system dependencies required for running healthcheck or potential package compilation
# Running apt-get update and install in a single layer, cleaning up apt cache to keep the image size small
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy only requirements.txt first to leverage Docker's build caching mechanism
# Changes to source files will not invalidate the cached dependencies layer
COPY requirements.txt .

# Install the Python dependencies specified in requirements.txt
# --no-cache-dir prevents storing pip cache, reducing image size
RUN pip install --no-cache-dir -r requirements.txt

# Copy all application files and directories into the container working directory
COPY . .

# Expose the default port that Streamlit runs on
EXPOSE 8501

# Configure a container health check to verify the Streamlit app is up and running
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl --fail http://localhost:8501/_stcore/health || exit 1

# Command to run the Streamlit application on container startup
ENTRYPOINT ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
