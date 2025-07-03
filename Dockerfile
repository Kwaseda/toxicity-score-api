# Use a specific Python runtime version for consistency
FROM python:3.10.12-slim-bullseye

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV MODEL_DIR=/app/enhanced_toxic_comment_model

# Set the working directory
WORKDIR /app

# Install essential build tools and clean up to reduce image size
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    build-essential \
    git \
    curl && \
    rm -rf /var/lib/apt/lists/*

# Copy only the requirements file initially to leverage Docker cache
COPY requirements.txt .

# Upgrade pip and install dependencies
RUN pip install --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy the application code and model directory
COPY core_api_refactored.py .
COPY .env .
COPY enhanced_toxic_comment_model ./enhanced_toxic_comment_model


# Expose the port the app runs on
EXPOSE 8000

# Run the application using Uvicorn
CMD ["uvicorn", "core_api_refactored:app", "--host", "0.0.0.0", "--port", "8000"]