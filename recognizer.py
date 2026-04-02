"""
recognizer.py – Full speech-to-text command capture using Vosk.

After the wake word fires, this module collects a fixed window of audio
and returns the best transcript.
"""

import json
import time
from vosk import Model, KaldiRecognizer  # type: ignore
from config import MODEL_PATH, SAMPLE_RATE, COMMAND_DURATION


class CommandRecognizer:
    def __init__(self, listener) -> None:
        self._listener = listener
        print("[recognizer] Loading Vosk model for command recognition…")
        model = Model(MODEL_PATH)
        self._rec = KaldiRecognizer(model, SAMPLE_RATE)
        self._rec.SetWords(True)
        print("[recognizer] Ready.")

    def capture_command(self, duration: float = None) -> str:
        """
        Record `duration` seconds of audio and return the transcribed text.
        Returns an empty string if nothing intelligible is detected.
        """
        if duration is None:
            duration = COMMAND_DURATION

        self._rec.Reset()
        deadline = time.time() + duration

        print(f"[recognizer] Listening for {duration}s…")
        while time.time() < deadline:
            block = self._listener.get_block(timeout=0.5)
            if block is None:
                continue
            self._rec.AcceptWaveform(block)

        result = json.loads(self._rec.FinalResult()).get("text", "").strip()
        print(f"[recognizer] Heard: '{result}'")
        return result
