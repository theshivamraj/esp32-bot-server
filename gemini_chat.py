import requests
import json
import time
import config
import logging

# Define a system prompt for your assistant
SYSTEM_PROMPT = (
    "You are a helpful and concise voice assistant. "
    "You are running on an IoT speaker. "
    "Keep your responses short and to the point."
)

def get_gemini_response(prompt, history):
    """
    Gets a chat response from the Gemini API, maintaining context.
    """
    
    # Format the history for the Gemini API
    api_history = []
    for item in history:
        role = "user" if item["role"] == "user" else "model"
        api_history.append({
            "role": role,
            "parts": [{"text": item["text"]}]
        })
        
    # Finally, add the new user prompt
    api_history.append({
        "role": "user",
        "parts": [{"text": prompt}]
    })

    # --- THIS IS THE FIX ---
    # The new model supports systemInstruction, so we use it directly.
    payload = {
        "contents": api_history,
        "systemInstruction": {
            "parts": [{"text": SYSTEM_PROMPT}]
        },
        "generationConfig": {
            "temperature": 0.7,
            "topP": 1.0,
            "maxOutputTokens": 256,
        }
    }
    
    headers = {'Content-Type': 'application/json'}
    
    max_retries = 3
    delay = 1
    for attempt in range(max_retries):
        try:
            response = requests.post(config.GEMINI_CHAT_URL, headers=headers, json=payload, timeout=20)
            
            if response.status_code == 200:
                result = response.json()
                
                if 'candidates' not in result or not result['candidates']:
                    logging.warning("Gemini returned no candidates.")
                    return "Sorry, I'm not sure how to respond to that."

                text = result['candidates'][0]['content']['parts'][0]['text']
                return text
            else:
                logging.error(f"Gemini API Error: {response.status_code} - {response.text}")
        
        except requests.exceptions.RequestException as e:
            logging.error(f"Gemini API request failed: {e}")
            
        time.sleep(delay)
        delay *= 2
        
    logging.error("Failed to get response from Gemini after all retries.")
    return None