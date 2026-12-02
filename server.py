"""Flask server for the ESP32 personal voice bot."""

from collections import deque
import logging
from flask import Flask, jsonify, request, send_from_directory
import config
import gemini_chat
import stt as speech_to_text
import tts as text_to_speech

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

app = Flask(__name__)

MAX_HISTORY = 20
chat_history: deque[dict[str, str]] = deque(maxlen=MAX_HISTORY)


@app.route("/health", methods=["GET"])
def health_check():
    """Simple health-check endpoint."""
    return jsonify({"status": "ok"}), 200


@app.route("/voice_chat", methods=["POST"])
def handle_voice_chat():
    """Receive raw PCM audio from ESP32, transcribe, query Gemini, and synthesize WAV reply."""
    try:
        raw_audio_data = request.data
        if not raw_audio_data:
            logger.warning("No data received in /voice_chat request.")
            return jsonify({"error": "No data received"}), 400

        logger.info("Received %d bytes of audio.", len(raw_audio_data))

        user_text = speech_to_text.transcribe_audio(raw_audio_data)
        if not user_text:
            logger.warning("Audio transcription failed.")
            return jsonify({"error": "Audio not understood"}), 400

        logger.info("Recognized Text: %s", user_text)

        gemini_text = gemini_chat.get_gemini_response(user_text, list(chat_history))
        if not gemini_text:
            logger.error("Failed to get response from Gemini.")
            return jsonify({"error": "Failed to get chat response"}), 500

        logger.info("Gemini Response: %s", gemini_text)

        chat_history.append({"role": "user", "text": user_text})
        chat_history.append({"role": "model", "text": gemini_text})

        if not text_to_speech.convert_text_to_audio(gemini_text, config.REPLY_PATH):
            logger.error("Failed to convert text to speech.")
            return jsonify({"error": "Failed to generate audio response"}), 500

        audio_url = f"http://{config.SERVER_IP}:{config.SERVER_PORT}/get_reply"
        logger.info("Returning URL: %s", audio_url)
        return jsonify({"audio_url": audio_url}), 200

    except Exception as exc:
        logger.error("Error in /voice_chat: %s", exc, exc_info=True)
        return jsonify({"error": "An internal server error occurred"}), 500


@app.route("/get_reply", methods=["GET"])
def get_reply_audio():
    """Serve the latest synthesized reply.wav with cache-busting headers."""
    try:
        response = send_from_directory(
            directory=str(config.BASE_DIR),
            path=config.REPLY_FILENAME,
            as_attachment=False,
        )
        response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"
        return response
    except Exception as exc:
        logger.error("Error serving audio file: %s", exc, exc_info=True)
        return jsonify({"error": "File not found"}), 404


@app.route("/reset_chat", methods=["POST"])
def reset_chat():
    """Clear the in-memory conversation history."""
    chat_history.clear()
    logger.info("Chat history reset.")
    return jsonify({"status": "Chat history cleared"}), 200


if __name__ == "__main__":
    logger.info("Starting Flask server on http://%s:%d", config.SERVER_IP, config.SERVER_PORT)
    app.run(host="0.0.0.0", port=config.SERVER_PORT, debug=config.FLASK_DEBUG)
