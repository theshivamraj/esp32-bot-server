import speech_recognition as sr
import config
import logging

# Initialize the recognizer once
try:
    r = sr.Recognizer()
except Exception as e:
    logging.error(f"Failed to initialize speech recognizer: {e}")
    r = None

def transcribe_audio(raw_data):
    """
    Transcribes raw audio data using Google's free web API.
    
    Args:
        raw_data (bytes): The raw PCM audio data from the ESP32.
        
    Returns:
        str: The transcribed text, or None if transcription fails.
    """
    if not r:
        logging.error("Speech recognizer not initialized.")
        return None
        
    try:
        # Create an AudioData object from the raw data
        audio_data = sr.AudioData(
            raw_data, 
            config.ESP_SAMPLE_RATE, 
            config.ESP_SAMPLE_WIDTH
        )
        
        # Recognize speech using Google's free web-based API
        text = r.recognize_google(audio_data)
        return text

    except sr.UnknownValueError:
        logging.warning("Google Speech Recognition could not understand audio")
        return None
    except sr.RequestError as e:
        logging.error(f"Could not request results from Google; {e}")
        return None
    except Exception as e:
        logging.error(f"Error in transcribe_audio: {e}", exc_info=True)
        return None