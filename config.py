"""Application configuration loaded from environment variables."""

import os
import socket
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent


def _detect_local_ip() -> str:
    """Return the machine's local LAN IP address, or 127.0.0.1 as fallback."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.connect(("8.8.8.8", 80))
            return sock.getsockname()[0]
    except OSError:
        return "127.0.0.1"


GOOGLE_API_KEY = os.environ.get("GOOGLE_API_KEY")
if not GOOGLE_API_KEY:
    raise ValueError("GOOGLE_API_KEY not found. Please set it in your .env file.")

# Network configuration
SERVER_IP = os.environ.get("SERVER_IP") or _detect_local_ip()
SERVER_PORT = int(os.environ.get("SERVER_PORT", "5000"))
FLASK_DEBUG = os.environ.get("FLASK_DEBUG", "false").lower() == "true"

# Audio configuration (must match ESP32 I2S mic/speaker settings)
ESP_SAMPLE_RATE = 16000  # 16 kHz
ESP_SAMPLE_WIDTH = 2     # 16-bit PCM = 2 bytes
TARGET_SAMPLE_RATE = 16000
REPLY_FILENAME = "reply.wav"
REPLY_PATH = BASE_DIR / REPLY_FILENAME

# Gemini API configuration
GEMINI_CHAT_MODEL = "gemini-2.5-flash"
GEMINI_TTS_MODEL = "gemini-2.5-flash-preview-tts"
API_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/models"

GEMINI_CHAT_URL = f"{API_BASE_URL}/{GEMINI_CHAT_MODEL}:generateContent?key={GOOGLE_API_KEY}"
GEMINI_TTS_URL = f"{API_BASE_URL}/{GEMINI_TTS_MODEL}:generateContent?key={GOOGLE_API_KEY}"

TTS_VOICE = "Kore"
