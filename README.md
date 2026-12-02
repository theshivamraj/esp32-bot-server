# ESP32 Personal Voice Bot Server

A Python/Flask backend server for an **ESP32-based personal voice assistant**. The ESP32 streams raw 16 kHz 16-bit mono PCM audio over HTTP, and the server transcribes it, generates a contextual response using **Google Gemini**, synthesizes speech via **Gemini TTS**, and serves a resampled `reply.wav` back to the ESP32.

---

## How It Works

```text
ESP32 (I2S Mic) ──POST raw PCM──▶ /voice_chat (Flask)
                                      │
                                      ├─▶ stt.py (Google Speech Recognition)
                                      ├─▶ gemini_chat.py (Gemini 2.5 Flash + history)
                                      └─▶ tts.py (Gemini TTS + pydub 16kHz WAV)
                                      │
ESP32 (I2S Speaker) ◀──GET /get_reply─┘  returns {"audio_url": "http://<SERVER_IP>:5000/get_reply"}
```

---

## Project Structure

```text
.
├── server.py          # Flask HTTP server & endpoints (/voice_chat, /get_reply, /reset_chat, /health)
├── config.py          # Environment variables, LAN IP detection, audio & Gemini model settings
├── stt.py             # Speech-to-Text via SpeechRecognition (16 kHz, 16-bit PCM)
├── gemini_chat.py     # Gemini chat API client with bounded conversation history
├── tts.py             # Gemini TTS client + pydub resampling to 16 kHz mono WAV
├── http_utils.py      # Shared HTTP POST helper with exponential backoff retries
├── requirements.txt   # Python dependencies
├── .env.example       # Sample environment configuration
└── .gitignore         # Ignores .env, __pycache__, virtualenvs, and generated audio files
```

---

## API Endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| `POST` | `/voice_chat` | Accepts raw 16 kHz 16-bit mono PCM audio bytes in the request body. Transcribes speech, queries Gemini with conversation history, generates `reply.wav`, and returns `{"audio_url": "http://<SERVER_IP>:<SERVER_PORT>/get_reply"}`. |
| `GET` | `/get_reply` | Serves the latest `reply.wav` with `no-cache` headers so the ESP32 always fetches the newest response. |
| `POST` | `/reset_chat` | Clears the in-memory conversation history (`MAX_HISTORY = 20` messages). |
| `GET` | `/health` | Returns `{"status": "ok"}` for connectivity checks. |

---

## Setup & Usage

**Prerequisites:** Python 3.10+ and a Google AI Studio API key.

1. **Create and activate a virtual environment:**
   ```bash
   python -m venv .venv
   # Windows
   .venv\Scripts\activate
   # macOS/Linux
   source .venv/bin/activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables:**
   Copy `.env.example` to `.env` and set your `GOOGLE_API_KEY`:
   ```bash
   cp .env.example .env
   ```
   Optional variables in `.env`:
   - `SERVER_IP` — Override the auto-detected local LAN IP returned in `audio_url` (useful if you have multiple network interfaces).
   - `SERVER_PORT` — Server port (default: `5000`).
   - `FLASK_DEBUG` — Set to `true` for local development (default: `false`).

4. **Run the server:**
   ```bash
   python server.py
   ```
   The server binds to `0.0.0.0` so your ESP32 on the same Wi-Fi/LAN can reach it.

---

## Audio Format Notes

- **Input (`ESP32 -> Server`):** Raw 16 kHz, 16-bit signed PCM, mono (`ESP_SAMPLE_RATE = 16000`, `ESP_SAMPLE_WIDTH = 2`).
- **Output (`Server -> ESP32`):** Standard WAV file resampled to `16000 Hz`, 16-bit mono (`TARGET_SAMPLE_RATE = 16000`).
