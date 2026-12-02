"""Gemini chat client with conversation history support."""

import logging
from typing import Optional
import config
from http_utils import post_json_with_retries

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = (
    "You are a helpful and concise voice assistant. "
    "You are running on an IoT speaker. "
    "Keep your responses short and to the point."
)


def get_gemini_response(prompt: str, history: list[dict[str, str]]) -> Optional[str]:
    """Get a chat response from the Gemini API while preserving conversation context."""
    api_history = [
        {
            "role": "user" if item["role"] == "user" else "model",
            "parts": [{"text": item["text"]}],
        }
        for item in history
    ]
    api_history.append({"role": "user", "parts": [{"text": prompt}]})

    payload = {
        "contents": api_history,
        "systemInstruction": {"parts": [{"text": SYSTEM_PROMPT}]},
        "generationConfig": {
            "temperature": 0.7,
            "topP": 1.0,
            "maxOutputTokens": 256,
        },
    }

    result = post_json_with_retries(config.GEMINI_CHAT_URL, payload, label="Gemini Chat")
    if result is None:
        return None

    candidates = result.get("candidates")
    if not candidates:
        logger.warning("Gemini returned no candidates.")
        return "Sorry, I'm not sure how to respond to that."

    try:
        return candidates[0]["content"]["parts"][0]["text"]
    except (KeyError, IndexError, TypeError) as exc:
        logger.error("Unexpected Gemini response structure: %s", exc)
        return None
