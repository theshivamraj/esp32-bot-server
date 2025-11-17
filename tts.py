import requests
import config
import logging
import base64
import re
import time
from pydub import AudioSegment # pydub is all we need!

def convert_text_to_audio(text_to_convert, output_filename="reply.wav"):
    """
    Converts text to audio using Gemini TTS, resamples with pydub,
    and saves as a WAV file.
    
    Args:
        text_to_convert (str): The text to synthesize.
        output_filename (str): The path to save the WAV file.
        
    Returns:
        bool: True if successful, False otherwise.
    """
    
    payload = {
        "model": config.GEMINI_TTS_MODEL,
        "contents": [{"parts": [{ "text": f"Say concisely: {text_to_convert}" }]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {
                "voiceConfig": {
                    "prebuiltVoiceConfig": { "voiceName": config.TTS_VOICE }
                }
            }
        },
    }
    
    headers = {'Content-Type': 'application/json'}
    max_retries = 3
    delay = 1

    for attempt in range(max_retries):
        try:
            response = requests.post(config.GEMINI_TTS_URL, headers=headers, json=payload, timeout=20)
            
            if response.status_code == 200:
                data = response.json()
                part = data['candidates'][0]['content']['parts'][0]
                b64_audio = part['inlineData']['data']
                mime_type = part['inlineData']['mimeType']
                
                # Decode the base64 audio
                pcm_data = base64.b64decode(b64_audio)
                
                # Extract the source sample rate
                match = re.search(r"rate=(\d+)", mime_type)
                source_rate = int(match.group(1)) if match else 24000
                logging.info(f"TTS generated audio at {source_rate}Hz.")

                # --- SIMPLIFIED RESAMPLING & SAVING ---
                
                # 1. Load raw PCM data into pydub
                audio_segment = AudioSegment(
                    data=pcm_data,
                    sample_width=2, # 16-bit (from config.ESP_SAMPLE_WIDTH)
                    frame_rate=source_rate,
                    channels=1 # Mono
                )
                
                # 2. Resample to target rate (if needed)
                if source_rate != config.TARGET_SAMPLE_RATE:
                    audio_segment = audio_segment.set_frame_rate(config.TARGET_SAMPLE_RATE)
                    logging.info(f"Resampled audio to {config.TARGET_SAMPLE_RATE}Hz.")
                    
                # 3. Export as WAV
                # This requires NO external programs like ffmpeg.
                audio_segment.export(output_filename, format="wav")
                logging.info(f"Successfully saved {output_filename}")
                return True

            else:
                logging.error(f"TTS API Error: {response.status_code} - {response.text}")

        except requests.exceptions.RequestException as e:
            logging.error(f"TTS API request failed: {e}")
        
        except Exception as e:
            logging.error(f"Error in text_to_speech: {e}", exc_info=True)
            return False

        time.sleep(delay)
        delay *= 2
        
    logging.error("Failed to generate TTS audio after all retries.")
    return False