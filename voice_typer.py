"""
voice_typer.py – Types transcribed text into the currently focused field.

Uses pyautogui to simulate keyboard input so any application that
accepts typing (browser address bar, chat app, document editor, etc.)
will receive the dictated text.
"""

import pyautogui
import time


def type_text(text: str) -> None:
    """
    Type `text` into whatever UI element currently has keyboard focus.
    A short pause before typing gives the user time to click a field.
    """
    if not text:
        print("[voice_typer] Nothing to type.")
        return

    print(f"[voice_typer] Typing: '{text}'")
    time.sleep(0.5)                      # brief pause before typing
    pyautogui.typewrite(text, interval=0.05)
    print("[voice_typer] Done.")
