"""
wake_word.py – Wake word detection using Vosk partial recognition.

Streams audio from the shared AudioListener and watches partial transcripts
for any phrase in WAKE_WORDS (case-insensitive substring match).
"""

import json
from vosk import Model, KaldiRecognizer  # type: ignore
from config import MODEL_PATH, SAMPLE_RATE, WAKE_WORDS


class WakeWordDetector:
    def __init__(self, listener) -> None:
        """
        listener: AudioListener instance (must be started before calling listen_for_wake)
        """
        self._listener = listener
        print("[wake] Loading Vosk model…")
        model = Model(MODEL_PATH)
        self._rec = KaldiRecognizer(model, SAMPLE_RATE)
        self._rec.SetWords(False)
        print("[wake] Model loaded. Listening for wake word…")

    def listen_for_wake(self) -> str:
        """Block until one of the WAKE_WORDS is detected.  Returns the matched phrase."""
        self._rec.Reset()
        while True:
            block = self._listener.get_block(timeout=1.0)
            if block is None:
                continue

            if self._rec.AcceptWaveform(block):
                result = json.loads(self._rec.Result()).get("text", "")
            else:
                result = json.loads(self._rec.PartialResult()).get("partial", "")

            if not result:
                continue

            result_lower = result.lower()
            for phrase in WAKE_WORDS:
                if phrase in result_lower:
                    print(f"[wake] Detected: '{result_lower}' → matched '{phrase}'")
                    self._rec.Reset()
                    return phrase
