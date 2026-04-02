"""
config.py – Central configuration for Jarvis Voice Automation Assistant
"""

import os

# ─────────────────────────────────────────────
# Paths
# ─────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "model")
ACTIVATION_SOUND = os.path.join(BASE_DIR, "assets", "wake.wav")

# ─────────────────────────────────────────────
# Wake words  (all lowercase – matching is case-insensitive)
# ─────────────────────────────────────────────
WAKE_WORDS = ["arivu", "wake up arivu", "hello arivu", "arrival", "i review"]

# ─────────────────────────────────────────────
# Audio settings
# ─────────────────────────────────────────────
SAMPLE_RATE = 16000        # Hz  – required by Vosk small EN model
BLOCK_SIZE  = 4000         # frames per audio chunk
CHANNELS    = 1

# ─────────────────────────────────────────────
# Command recognition window
# ─────────────────────────────────────────────
COMMAND_DURATION = 5       # seconds to listen for a command

# ─────────────────────────────────────────────
# WhatsApp contacts  { display_name: phone_with_country_code }
# Edit this dict to add your own contacts.
# ─────────────────────────────────────────────
WHATSAPP_CONTACTS: dict[str, str] = {
    "mom":    "+919946640134",
    "dad":    "+917559910134",
    "nishal": "+919947284411",
    "monkey": "+919544553115",
}
# ─────────────────────────────────────────────
# Web UI Settings
# ─────────────────────────────────────────────
WEB_UI_PORT = 5000
SPEAK_ENABLED = False  # Set to False to mute Jarvis's voice
