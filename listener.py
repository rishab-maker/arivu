"""
listener.py – Continuous microphone capture using SoundDevice.

Pushes raw PCM blocks into a thread-safe queue so that the wake-word
detector and command recognizer can consume audio without blocking each other.
"""

import queue
import threading
import sounddevice as sd
from config import SAMPLE_RATE, BLOCK_SIZE, CHANNELS


class AudioListener:
    """
    Opens a SoundDevice input stream and feeds raw audio bytes into
    a Queue.  Call start() before reading, stop() to shut down.
    """

    def __init__(self, maxsize: int = 50) -> None:
        self._queue: "queue.Queue[bytes]" = queue.Queue(maxsize=maxsize)
        self._stream = None
        self._lock = threading.Lock()

    # ─── public API ───────────────────────────────────────────────────────

    def start(self) -> None:
        with self._lock:
            if self._stream is not None:
                return
            self._stream = sd.RawInputStream(
                samplerate=SAMPLE_RATE,
                blocksize=BLOCK_SIZE,
                dtype="int16",
                channels=CHANNELS,
                callback=self._callback,
            )
            self._stream.start()

    def stop(self) -> None:
        with self._lock:
            if self._stream:
                self._stream.stop()
                self._stream.close()
                self._stream = None

    def get_block(self, timeout: float = 1.0):
        """Return the next audio block, or None if the timeout expires."""
        try:
            return self._queue.get(timeout=timeout)
        except queue.Empty:
            return None

    # ─── internal ─────────────────────────────────────────────────────────

    def _callback(self, indata, frames, time_info, status) -> None:
        if status:
            print(f"[listener] Audio status: {status}")
        try:
            self._queue.put_nowait(bytes(indata))
        except queue.Full:
            pass  # drop frame rather than block the audio callback
