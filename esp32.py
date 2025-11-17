import speech_recognition as sr
from flask import Flask, request, jsonify

# Initialize Flask app
app = Flask(__name__)

# Initialize the speech recognizer
r = sr.Recognizer()

# Define the sample rate and width (must match ESP32)
SAMPLE_RATE = 16000  # 16kHz
SAMPLE_WIDTH = 2     # 16-bit = 2 bytes

@app.route('/upload_audio', methods=['POST'])
def upload_audio():
    print("Receiving audio data...")
    
    # Get the raw binary data from the request
    raw_data = request.data
    
    if not raw_data:
        print("No data received!")
        return jsonify({"error": "No data received"}), 400

    print(f"Received {len(raw_data)} bytes of audio.")

    # Convert raw data to an AudioData object
    try:
        audio_data = sr.AudioData(raw_data, SAMPLE_RATE, SAMPLE_WIDTH)
    except Exception as e:
        print(f"Error creating AudioData: {e}")
        return jsonify({"error": str(e)}), 500

    # Try to recognize the speech using Google's free web API
    try:
        # --- This is where the conversion happens ---
        text = r.recognize_google(audio_data)
        
        print(f"Recognized Text: {text}")
        return jsonify({"text": text}), 200

    except sr.UnknownValueError:
        print("Google Speech Recognition could not understand audio")
        return jsonify({"error": "Audio not understood"}), 400
        
    except sr.RequestError as e:
        print(f"Could not request results from Google; {e}")
        return jsonify({"error": "API request failed"}), 500

if __name__ == '__main__':
    print("Starting Flask server...")
    # IMPORTANT: host='0.0.0.0' makes the server accessible 
    # from other devices on your network (like your ESP32).
    app.run(host='0.0.0.0', port=5000, debug=True)