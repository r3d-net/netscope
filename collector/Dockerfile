FROM python:3.9-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    nmap \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy collector script
COPY collector.py .

# Create non-root user for security
RUN useradd -m -u 1000 collector && chown -R collector:collector /app
USER collector

# Run the collector
CMD ["python", "collector.py"]
