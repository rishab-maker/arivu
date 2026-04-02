"""
audio.py – Activation chime generator and VLC-based playback
"""

import os
import struct
import math
import wave
import threading


def generate_chime(path: str) -> None:
    """
    Generate a pleasant two-tone activation chime and save it as a WAV file.
    Uses only stdlib (wave + struct) – no numpy or external deps required.
    """
    os.makedirs(os.path.dirname(path), exist_ok=True)

    sample_rate = 44100
    duration    = 0.35          # seconds per tone
    tones       = [880, 1046]   # A5 → C6 (pleasant "ding")
    amplitude   = 22000

    frames = []
    for freq in tones:
        for i in range(int(sample_rate * duration)):
            # Sine wave with simple linear fade-out envelope
            t       = i / sample_rate
            envelope = max(0.0, 1.0 - t / duration)
            sample  = int(amplitude * envelope * math.sin(2 * math.pi * freq * t))
            frames.append(struct.pack("<h", sample))

    with wave.open(path, "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(b"".join(frames))


def play_sound(path: str) -> None:
    """
    Play a WAV/MP3 file using python-vlc.
    Falls back to a no-op if VLC is not available so the rest of the
    assistant keeps running even on headless machines.
    """
    try:
        import vlc  # type: ignore
        player = vlc.MediaPlayer(path)
        player.play()
        # Let VLC load and start
        import time
        time.sleep(0.1)
        # Block until playback finishes (up to 5 s)
        for _ in range(50):
            state = player.get_state()
            if state in (vlc.State.Ended, vlc.State.Error, vlc.State.Stopped):
                break
            time.sleep(0.1)
    except Exception as exc:
        print(f"[audio] Could not play sound: {exc}")


def play_sound_async(path: str) -> None:
    """Non-blocking wrapper – plays the chime in a background thread."""
    threading.Thread(target=play_sound, args=(path,), daemon=True).start()
