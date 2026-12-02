"""Speech-to-Text helper for raw PCM audio from the ESP32."""

import logging
from typing import Optional
import speech_recognition as sr
import config

logger = logging.getLogger(__name__)

try:
    _recognizer: Optional[sr.Recognizer] = sr.Recognizer()
except Exception as exc:
    logger.error("Failed to initialize speech recognizer: %s", exc)
    _recognizer = None


def transcribe_audio(raw_data: bytes) -> Optional[str]:
    """Transcribe raw 16-bit mono PCM audio bytes using Google Speech Recognition."""
    if _recognizer is None:
        logger.error("Speech recognizer not initialized.")
        return None

    try:
        audio_data = sr.AudioData(
            raw_data,
            config.ESP_SAMPLE_RATE,
            config.ESP_SAMPLE_WIDTH,
        )
        return _recognizer.recognize_google(audio_data)
    except sr.UnknownValueError:
        logger.warning("Google Speech Recognition could not understand audio.")
        return None
    except sr.RequestError as exc:
        logger.error("Google Speech Recognition request failed: %s", exc)
        return None
    except Exception as exc:
        logger.error("Unexpected error in transcribe_audio: %s", exc, exc_info=True)
        return None
