FROM python:3.10-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    make \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Download spaCy model with retry mechanism
RUN for i in 1 2 3; do \
        python -m spacy download en_core_web_sm && break || sleep 10; \
    done

# If spaCy download still fails, install via alternative method
RUN python -c "import spacy; spacy.cli.download('en_core_web_sm')" || true

# Copy application code
COPY . .

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]