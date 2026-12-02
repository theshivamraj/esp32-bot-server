"""Text-to-Speech helper using Gemini TTS and pydub WAV resampling."""

import base64
import logging
import re
from pathlib import Path
from typing import Union
from pydub import AudioSegment
import config
from http_utils import post_json_with_retries

logger = logging.getLogger(__name__)


def convert_text_to_audio(
    text_to_convert: str,
    output_filename: Union[str, Path] = config.REPLY_PATH,
) -> bool:
    """Synthesize text via Gemini TTS, resample to TARGET_SAMPLE_RATE, and save as WAV."""
    payload = {
        "model": config.GEMINI_TTS_MODEL,
        "contents": [{"parts": [{"text": f"Say concisely: {text_to_convert}"}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {
                "voiceConfig": {
                    "prebuiltVoiceConfig": {"voiceName": config.TTS_VOICE}
                }
            },
        },
    }

    data = post_json_with_retries(config.GEMINI_TTS_URL, payload, label="Gemini TTS")
    if data is None:
        return False

    try:
        part = data["candidates"][0]["content"]["parts"][0]
        inline_data = part["inlineData"]
        pcm_data = base64.b64decode(inline_data["data"])
        mime_type = inline_data.get("mimeType", "")
    except (KeyError, IndexError, TypeError, ValueError) as exc:
        logger.error("Unexpected TTS response structure: %s", exc)
        return False

    match = re.search(r"rate=(\d+)", mime_type)
    source_rate = int(match.group(1)) if match else 24000
    logger.info("TTS generated audio at %dHz.", source_rate)

    try:
        audio_segment = AudioSegment(
            data=pcm_data,
            sample_width=config.ESP_SAMPLE_WIDTH,
            frame_rate=source_rate,
            channels=1,
        )

        if source_rate != config.TARGET_SAMPLE_RATE:
            audio_segment = audio_segment.set_frame_rate(config.TARGET_SAMPLE_RATE)
            logger.info("Resampled audio to %dHz.", config.TARGET_SAMPLE_RATE)

        audio_segment.export(str(output_filename), format="wav")
        logger.info("Saved synthesized audio to %s", output_filename)
        return True
    except Exception as exc:
        logger.error("Error processing or saving TTS audio: %s", exc, exc_info=True)
        return False
