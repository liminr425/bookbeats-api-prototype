import os
import logging
from pathlib import Path

import httpx
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")

logger = logging.getLogger(__name__)

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")


async def send_telegram_alert(message: str) -> bool:
    """Send an alert to the configured Telegram group."""

    if not BOT_TOKEN or not CHAT_ID:
        logger.warning("Telegram credentials are not configured.")
        return False

    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.post(
                url,
                json={
                    "chat_id": CHAT_ID,
                    "text": message,
                },
            )

            response.raise_for_status()
            result = response.json()

            if not result.get("ok"):
                logger.error("Telegram rejected the message.")
                return False

        logger.info("Telegram alert delivered.")
        return True

    except Exception:
        logger.exception("Could not deliver Telegram alert.")
        return False