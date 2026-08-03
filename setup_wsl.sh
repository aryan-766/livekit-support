#!/bin/bash
# ─────────────────────────────────────────────────────────────────
# Ambrane LiveKit Voice Agent — WSL/Linux Setup Script
# Run this inside WSL Ubuntu after cloning/copying the project
# Usage: bash setup_wsl.sh
# ─────────────────────────────────────────────────────────────────

set -e
echo ""
echo "========================================================"
echo "  Ambrane LiveKit Agent — WSL Setup"
echo "========================================================"

# 1. System dependencies
echo ""
echo "[1/5] Installing system packages..."
sudo apt-get update -qq
sudo apt-get install -y -qq \
    python3 python3-pip python3-venv \
    portaudio19-dev libsndfile1 \
    ffmpeg libavcodec-dev libavformat-dev \
    build-essential curl git

# 2. Create virtual environment
echo ""
echo "[2/5] Setting up Python virtual environment..."
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_DIR"

if [ ! -d "venv_linux" ]; then
    python3 -m venv venv_linux
    echo "venv_linux created."
else
    echo "venv_linux already exists, skipping."
fi

source venv_linux/bin/activate

# 3. Install Python dependencies
echo ""
echo "[3/5] Installing Python packages..."
pip install --quiet --upgrade pip
pip install --quiet \
    livekit-agents \
    livekit-plugins-openai \
    livekit-plugins-deepgram \
    livekit-plugins-silero \
    livekit-plugins-google \
    httpx \
    structlog \
    pydantic \
    pydantic-settings \
    python-dotenv \
    numpy

# 4. Verify imports
echo ""
echo "[4/5] Verifying imports..."
python3 -c "
import av
print('  av (PyAV)         : OK')
from livekit.agents import llm
print('  livekit-agents    : OK')
from livekit.plugins import deepgram, openai, silero
print('  livekit-plugins   : OK')
from dotenv import load_dotenv
load_dotenv()
from config import settings
print('  config/settings   : OK')
print('  Deepgram key      :', 'SET' if settings.DEEPGRAM_API_KEY and 'your_' not in settings.DEEPGRAM_API_KEY else 'MISSING')
print('  Groq key          :', 'SET' if settings.GROQ_API_KEY and 'your_' not in settings.GROQ_API_KEY else 'MISSING')
print('  LiveKit URL       :', settings.LIVEKIT_URL)
"

# 5. Done
echo ""
echo "[5/5] Setup complete!"
echo ""
echo "========================================================"
echo "  To start the voice agent, run:"
echo ""
echo "    source venv_linux/bin/activate"
echo "    python3 agent.py start"
echo ""
echo "  To run CLI simulator (no microphone needed):"
echo "    python3 simulate_call.py"
echo "========================================================"
