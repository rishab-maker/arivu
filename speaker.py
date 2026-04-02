import subprocess
import os
import threading

# ─────────────────────────────────────────────────────────────────────────────
# CONFIGURATION
# ─────────────────────────────────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "assets/voice_model/arivu.onnx")
PIPER_BIN  = os.path.join(BASE_DIR, "venv/bin/piper")

class Speaker:
    def __init__(self):
        self.lock = threading.Lock()
        self.current_proc = None # Track the active playback process
        if not os.path.exists(MODEL_PATH):
            print(f"[speaker] WARNING: Voice model not found at {MODEL_PATH}")

    def stop(self):
        """Immediately stop any ongoing speech."""
        with self.lock:
            if self.current_proc and self.current_proc.poll() is None:
                print("[speaker] Stopping ongoing speech...")
                self.current_proc.terminate()
                self.current_proc = None

    def speak(self, text: str):
        """
        Convert text to speech using Piper (Paul Bettany clone) and play it.
        """
        if not os.path.exists(MODEL_PATH):
            print(f"[speaker] Model missing. Arivu would have said: '{text}'")
            return

        # Stop any current speech before starting new one
        self.stop()

        print(f"[speaker] Arivu says: '{text}'")
        
        # Use a temporary file for the generated speech
        temp_wav = "/tmp/arivu_speech.wav"
        
        try:
            with self.lock:
                # 1. Generate speech
                subprocess.run([
                    PIPER_BIN,
                    "--model", MODEL_PATH,
                    "--output_file", temp_wav
                ], input=text.encode('utf-8'), check=True, capture_output=True)
                
                # 2. Play speech using aplay in the background so we can track it
                self.current_proc = subprocess.Popen(["aplay", "-q", temp_wav])
                
            # Wait for playback to finish
            self.current_proc.wait()
            
            with self.lock:
                self.current_proc = None
                # 3. Clean up
                if os.path.exists(temp_wav):
                    os.remove(temp_wav)
        except Exception as e:
            print(f"[speaker] Error in TTS playback: {e}")

# Singleton instance
_instance = Speaker()

def speak(text: str):
    """Global convenience function for speaking."""
    _instance.speak(text)

def stop():
    """Global convenience function to stop speaking."""
    _instance.stop()
