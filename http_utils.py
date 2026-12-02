"""Shared HTTP helpers with exponential backoff retries."""

import logging
import time
from typing import Any, Optional
import requests

logger = logging.getLogger(__name__)


def post_json_with_retries(
    url: str,
    payload: dict[str, Any],
    *,
    timeout: int = 20,
    max_retries: int = 3,
    label: str = "API",
) -> Optional[dict[str, Any]]:
    """POST JSON payload to `url` with exponential backoff, returning parsed JSON or None."""
    headers = {"Content-Type": "application/json"}
    delay = 1

    for attempt in range(1, max_retries + 1):
        try:
            response = requests.post(url, headers=headers, json=payload, timeout=timeout)
            if response.status_code == 200:
                return response.json()
            logger.error(
                "%s error (attempt %d/%d): %d - %s",
                label,
                attempt,
                max_retries,
                response.status_code,
                response.text,
            )
        except requests.exceptions.RequestException as exc:
            logger.error(
                "%s request failed (attempt %d/%d): %s",
                label,
                attempt,
                max_retries,
                exc,
            )

        if attempt < max_retries:
            time.sleep(delay)
            delay *= 2

    logger.error("%s request failed after %d attempts.", label, max_retries)
    return None
