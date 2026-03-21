# Use a lightweight Python 3.12 image
FROM python:3.12-slim

# Set the working directory inside the container
WORKDIR /app

# Install system dependencies (optional but recommended for Polars/Streamlit)
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy only requirements first to leverage Docker caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of your source code (src, models, etc.)
COPY . .

# Expose Streamlit's default port
EXPOSE 8501

# Run the Streamlit app
# --server.address=0.0.0.0 ensures it's accessible outside the container
ENTRYPOINT ["streamlit", "run", "src/SOAPapp.py", "--server.port=8501", "--server.address=0.0.0.0"]