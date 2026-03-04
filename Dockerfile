# Quantum Communications & Bitcoin Cryptography Study Environment
# Python 3.11 with Jupyter and scientific stack
FROM python:3.11-slim

WORKDIR /app

# Install system deps for some crypto libs
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libffi-dev \
    && rm -rf /var/lib/apt/lists/*

# Copy dependency file first for better layer caching
COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

# Copy project
COPY . .

# Expose Jupyter
EXPOSE 8888

# Default: run Jupyter Lab
CMD ["jupyter", "lab", "--ip=0.0.0.0", "--port=8888", "--no-browser", "--allow-root"]
