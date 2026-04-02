"""
main.py – Jarvis Voice Automation Assistant entry point.

Run with:
    python3 main.py

Prerequisites:
    1. sudo apt install vlc portaudio19-dev
    2. pip3 install -r requirements.txt
    3. Place a Vosk model in the model/ directory
       (see README.md for download instructions)
"""

import os
import sys

# ── Guard: model must exist before importing Vosk-dependent modules ─────────
from config import MODEL_PATH, ACTIVATION_SOUND
if not os.path.isdir(MODEL_PATH):
    print("=" * 60)
    print("ERROR: Vosk model not found.")
    print(f"Expected directory: {MODEL_PATH}")
    print()
    print("Download with:")
    print("  wget https://alphacephei.com/vosk/models/vosk-model-small-en-us-0.15.zip")
    print("  unzip vosk-model-small-en-us-0.15.zip")
    print("  mv vosk-model-small-en-us-0.15 model")
    print("=" * 60)
    sys.exit(1)

from audio      import generate_chime, play_sound_async
from listener   import AudioListener
from wake_word  import WakeWordDetector
from recognizer import CommandRecognizer
import commands


BANNER = """
╔══════════════════════════════════════════╗
║   A R I V U  –  Neural Assistant         ║
║   Say 'Arivu' to wake me up.             ║
║   (Build: 2026-03-29 19:18-ETH)          ║
╚══════════════════════════════════════════╝
"""


def main() -> None:
    print(BANNER)

    # Generate activation chime if it doesn't exist yet
    if not os.path.isfile(ACTIVATION_SOUND):
        print("[main] Generating activation chime…")
        generate_chime(ACTIVATION_SOUND)

    # Start shared microphone listener
    listener = AudioListener()
    listener.start()

    # Load speech models (shared; loading once is faster)
    wake_detector = WakeWordDetector(listener)
    recognizer    = CommandRecognizer(listener)

    # ── Start Web UI Server ──────────────────────────────────────────────────
    import threading
    from webapp.server import app as flask_app
    from config import WEB_UI_PORT
    
    def run_flask():
        # Disable logging for a cleaner console
        import logging
        log = logging.getLogger('werkzeug')
        log.setLevel(logging.ERROR)
        flask_app.run(host='0.0.0.0', port=WEB_UI_PORT, debug=False, use_reloader=False)

    ui_thread = threading.Thread(target=run_flask, daemon=True)
    ui_thread.start()
    
    # ── Start Telegram 'Exosphere' Link (Isolated Process) ──────────────────
    import multiprocessing
    from telegram_bot import start_bot
    
    tg_process = multiprocessing.Process(target=start_bot, daemon=True)
    tg_process.start()

    print(f"\n🚀 Arivu Web UI is online at http://localhost:{WEB_UI_PORT}")
    print("📡 Arivu Exosphere (Telegram) is ACTIVE.")
    print("[main] Listening for wake word, Web HUD, OR Telegram commands...\n")

    def keyboard_input_thread():
        while True:
            try:
                cmd = input("⌨️ Type command: ").strip()
                if cmd:
                    matched, res = commands.execute(cmd)
                    if res:
                        print(f"\n[Arivu] {res}")
            except EOFError:
                break
            except Exception as e:
                print(f"[text] Error: {e}")

    text_thread = threading.Thread(target=keyboard_input_thread, daemon=True)
    text_thread.start()

    try:
        while True:
            # Step 1 – wait for wake word (blocks until 'Jarvis' is heard)
            wake_detector.listen_for_wake()

            # Step 2 – Silent confirm
            print("\n🔵 Arivu activated! (Listening for command...)\n")

            # Step 3 – capture command
            text = recognizer.capture_command()

            if not text:
                continue

            # Step 4 – execute command
            matched, res = commands.execute(text)
            if res:
                print(f"[Arivu] {res}")
            print("\n[main] Waiting for next command...\n")

    except KeyboardInterrupt:
        print("\n[main] Interrupted. Shutting down Arivu…")
        listener.stop()
        sys.exit(0)


if __name__ == "__main__":
    main()
