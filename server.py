from flask import Flask, request, jsonify, Response, send_from_directory
import config
import stt as speech_to_text
import gemini_chat
import tts as text_to_speech
import logging
import os

# Configure logging
# This will print INFO level logs to your terminal
logging.basicConfig(level=logging.INFO)

app = Flask(__name__)

# Simple in-memory chat history. 
# For production, you'd use a database (like Firestore) 
# to store history per-user.
chat_history = []
MAX_HISTORY = 20 # Keep the last 20 messages

@app.route('/voice_chat', methods=['POST'])
def handle_voice_chat():
    """
    Main endpoint to receive audio, get a chat response, 
    and return a JSON URL to the new audio.
    """
    try:
        # 1. Get raw audio data from ESP32
        raw_audio_data = request.data
        if not raw_audio_data:
            logging.warning("No data received in request.")
            return jsonify({"error": "No data received"}), 400
        
        logging.info(f"Received {len(raw_audio_data)} bytes of audio.")

        # 2. Convert Speech to Text
        user_text = speech_to_text.transcribe_audio(raw_audio_data)
        if not user_text:
            logging.warning("Audio transcription failed.")
            return jsonify({"error": "Audio not understood"}), 400
        
        logging.info(f"Recognized Text: {user_text}")

        # 3. Get response from Gemini Chat
        gemini_text = gemini_chat.get_gemini_response(user_text, chat_history)
        if not gemini_text:
            logging.error("Failed to get response from Gemini.")
            return jsonify({"error": "Failed to get chat response"}), 500
        
        logging.info(f"Gemini Response: {gemini_text}")

        # 4. Update chat history
        chat_history.append({"role": "user", "text": user_text})
        chat_history.append({"role": "model", "text": gemini_text})
        # Trim history if it's too long
        if len(chat_history) > MAX_HISTORY:
            chat_history.pop(0)
            chat_history.pop(0)

        # 5. Convert Gemini's text response back to WAV file
        audio_save_path = "reply.wav" 
        success = text_to_speech.convert_text_to_audio(gemini_text, audio_save_path)
        
        if not success:
            logging.error("Failed to convert text to speech.")
            return jsonify({"error": "Failed to generate audio response"}), 500
        
        # 6. Return the URL to the new MP3 file
        # Uses the IP you set in config.py
        audio_url = f"http://{config.YOUR_SERVER_IP}:5000/get_reply"
        logging.info(f"Returning URL: {audio_url}")
        
        return jsonify({"audio_url": audio_url})

    except Exception as e:
        logging.error(f"Error in /voice_chat: {e}", exc_info=True)
        return jsonify({"error": "An internal server error occurred"}), 500

# --- NEW ENDPOINT ---
@app.route('/get_reply', methods=['GET'])
def get_reply_audio():
    """
    Serves the most recent reply.mp3 file.
    """
    try:
        # We add cache-busting headers to ensure the ESP32
        # always fetches the *newest* file and not an old cached one.
        response = send_from_directory(
            directory=os.getcwd(), # Serves from the root project folder
            path="reply.wav", 
            as_attachment=False
        )
        response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"
        return response
    except Exception as e:
        logging.error(f"Error serving audio file: {e}", exc_info=True)
        return jsonify({"error": "File not found"}), 404


@app.route('/reset_chat', methods=['POST'])
def reset_chat():
    """
    An endpoint to clear the chat history, useful for debugging.
    """
    global chat_history
    chat_history = []
    logging.info("Chat history reset.")
    return jsonify({"status": "Chat history cleared"}), 200

if __name__ == '__main__':
    logging.info(f"Starting Flask server on http://{config.YOUR_SERVER_IP}:5000")
    # host='0.0.0.0' makes it accessible on your local network
    app.run(host='0.0.0.0', port=5000, debug=True)