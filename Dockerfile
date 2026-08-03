# ── Ambrane LiveKit Voice Agent ─────────────────────────────────
FROM python:3.11-slim

# System dependencies (ffmpeg for PyAV audio — no DLL block in Linux!)
RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    libsndfile1 \
    portaudio19-dev \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy project files
COPY . .

# Run the agent
CMD ["python3", "agent.py", "start"]
