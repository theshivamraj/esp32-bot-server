import os
from dotenv import load_dotenv

# Load environment variables from a .env file
load_dotenv()

# --- Google API Key ---
# IMPORTANT: Get your key from Google AI Studio
GOOGLE_API_KEY = os.environ.get("GOOGLE_API_KEY")
if not GOOGLE_API_KEY:
    raise ValueError("GOOGLE_API_KEY not found. Please set it in your .env file.")

# --- Server IP Config ---
# !!! IMPORTANT !!!
# You MUST change this to your computer's IP address on your local network.
# On Windows, open 'cmd' and type 'ipconfig' (Look for "IPv4 Address").
# On Mac/Linux, open a terminal and type 'ifconfig' or 'ip a' (Look for "inet").
# It will look like "192.168.1.X" or "10.0.0.X", NOT "127.0.0.1".
YOUR_SERVER_IP = "172.25.97.118" # <-- !!! CHANGE THIS LINE !!!

# --- Audio Config (Must match your ESP32 settings) ---
ESP_SAMPLE_RATE = 16000 # 16kHz
ESP_SAMPLE_WIDTH = 2    # 16-bit = 2 bytes

# --- Target Audio Config (What we send back to the ESP32) ---
# We will resample the TTS output to this rate
TARGET_SAMPLE_RATE = 16000

# --- Gemini API Config ---
# --- THIS IS THE FIX ---
# Changed to the standard, public model to avoid API errors.
GEMINI_CHAT_MODEL = "gemini-2.5-flash" 
GEMINI_TTS_MODEL = "gemini-2.5-flash-preview-tts" # This model name is correct
API_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/models"

GEMINI_CHAT_URL = f"{API_BASE_URL}/{GEMINI_CHAT_MODEL}:generateContent?key={GOOGLE_API_KEY}"
GEMINI_TTS_URL = f"{API_BASE_URL}/{GEMINI_TTS_MODEL}:generateContent?key={GOOGLE_API_KEY}"

# --- TTS Voice Config ---
TTS_VOICE = "Kore"