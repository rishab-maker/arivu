"""
test_commands.py – Offline unit tests for the Jarvis command parser.

No microphone, no Vosk model, no VLC required.
Run with:  python3 -m pytest test_commands.py -v
"""

import sys, os
sys.path.insert(0, os.path.dirname(__file__))

# ── Patch heavy imports so tests run without hardware/models ──────────────
import unittest.mock as mock

# Stub out sounddevice so listener.py can be imported without hardware
sys.modules.setdefault("sounddevice", mock.MagicMock())
sys.modules.setdefault("vosk",        mock.MagicMock())
sys.modules.setdefault("vlc",         mock.MagicMock())
sys.modules.setdefault("pyautogui",   mock.MagicMock())

import pytest
import webbrowser
import subprocess


# ── Import the module under test AFTER stubbing ───────────────────────────
import commands


# ─────────────────────────────────────────────────────────────────────────────
# Fixtures
# ─────────────────────────────────────────────────────────────────────────────

@pytest.fixture(autouse=True)
def no_browser(monkeypatch):
    """Prevent any real browser from opening during tests."""
    monkeypatch.setattr(webbrowser, "open", mock.MagicMock())
    yield webbrowser.open


@pytest.fixture(autouse=True)
def no_subprocess(monkeypatch):
    monkeypatch.setattr(subprocess, "Popen", mock.MagicMock())
    monkeypatch.setattr(subprocess, "run",   mock.MagicMock())
    yield


# ─────────────────────────────────────────────────────────────────────────────
# Tests – Website opening
# ─────────────────────────────────────────────────────────────────────────────

def test_open_youtube(no_browser):
    result = commands.execute("open youtube")
    assert result is True
    no_browser.assert_called_once()
    assert "youtube" in no_browser.call_args[0][0].lower()


def test_open_google(no_browser):
    result = commands.execute("open google")
    assert result is True
    assert "google" in no_browser.call_args[0][0].lower()


def test_open_github(no_browser):
    result = commands.execute("Open GitHub")
    assert result is True
    assert "github" in no_browser.call_args[0][0].lower()


# ─────────────────────────────────────────────────────────────────────────────
# Tests – Search
# ─────────────────────────────────────────────────────────────────────────────

def test_search_youtube(no_browser):
    result = commands.execute("search youtube for lo-fi music")
    assert result is True
    url = no_browser.call_args[0][0]
    assert "youtube.com/results" in url
    assert "lo" in url.lower()


def test_search_google(no_browser):
    result = commands.execute("search google for Python tutorials")
    assert result is True
    url = no_browser.call_args[0][0]
    assert "google.com/search" in url


def test_play_on_youtube(no_browser):
    result = commands.execute("play shape of you on youtube")
    assert result is True
    url = no_browser.call_args[0][0]
    assert "youtube.com/results" in url


# ─────────────────────────────────────────────────────────────────────────────
# Tests – WhatsApp
# ─────────────────────────────────────────────────────────────────────────────

def test_whatsapp_send(no_browser, monkeypatch):
    import config
    monkeypatch.setitem(config.WHATSAPP_CONTACTS, "alice", "+919999999999")
    result = commands.execute("send a whatsapp to alice saying hello there")
    assert result is True
    url = no_browser.call_args[0][0]
    assert "web.whatsapp.com" in url
    assert "919999999999" in url
    assert "hello" in url.lower()


def test_whatsapp_unknown_contact(capsys):
    result = commands.execute("send whatsapp to unknownperson saying hi")
    # Should return True (matched the WhatsApp pattern) but log a warning
    assert result is True
    captured = capsys.readouterr()
    assert "not found" in captured.out.lower()


# ─────────────────────────────────────────────────────────────────────────────
# Tests – Voice typing
# ─────────────────────────────────────────────────────────────────────────────

def test_type_text(monkeypatch):
    typed = []
    monkeypatch.setattr("voice_typer.type_text", lambda t: typed.append(t))
    result = commands.execute("type hello world")
    assert result is True
    assert typed == ["hello world"]


def test_write_text(monkeypatch):
    typed = []
    monkeypatch.setattr("voice_typer.type_text", lambda t: typed.append(t))
    result = commands.execute("write this is a test")
    assert result is True
    assert "this is a test" in typed


# ─────────────────────────────────────────────────────────────────────────────
# Tests – Edge cases
# ─────────────────────────────────────────────────────────────────────────────

def test_empty_input():
    result = commands.execute("")
    assert result is False


def test_unrecognized_command(capsys):
    result = commands.execute("do a barrel roll")
    assert result is False
    captured = capsys.readouterr()
    assert "no command matched" in captured.out.lower()


def test_case_insensitivity(no_browser):
    result = commands.execute("OPEN YOUTUBE")
    assert result is True
