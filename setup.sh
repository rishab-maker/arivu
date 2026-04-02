#!/bin/bash
# ARIVU NEURAL INSTALLER (Mark XLVII)
# Automated Setup for Linux / macOS

echo "💎 ARIVU: INITIALIZING NEURAL NODE..."

# 1. System Dependencies
echo "📦 Installing System Dependencies (Requires sudo)..."
sudo apt update && sudo apt install -y vlc portaudio19-dev python3-pip python3-venv unzip wget

# 2. Virtual Environment
echo "🐍 Creating Neural Sandbox (venv)..."
python3 -m venv venv
source venv/bin/bin/activate

# 3. Python Dependencies
echo "📚 Synchronizing Python Libraries..."
pip install -r requirements.txt

# 4. Neural Core (Vosk Model)
if [ ! -d "model" ]; then
    echo "🧠 Downloading Vosk Neural Model (Small EN)..."
    wget https://alphacephei.com/vosk/models/vosk-model-small-en-us-0.15.zip
    unzip vosk-model-small-en-us-0.15.zip
    mv vosk-model-small-en-us-0.15 model
    rm vosk-model-small-en-us-0.15.zip
fi

# 5. Env Configuration
if [ ! -f ".env" ]; then
    echo "⚙️ Creating default .env template..."
    cp .env.example .env
    echo "⚠️ ALERT: Please edit your .env file with your API keys and Telegram ID!"
fi

echo "✅ ARIVU: SATELLITE LINK READY."
echo "Launch with: ./venv/bin/python3 main.py"
