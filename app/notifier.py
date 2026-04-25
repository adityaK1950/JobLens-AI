"""Webhook notifier — fires n8n and Slack notifications after document ingestion."""

from datetime import datetime

import httpx

from app import config
from app.logger import get_logger

_logger = get_logger(__name__)


class Notifier:
    """Sends fire-and-forget webhook notifications; never raises."""

    async def notify(self, doc_id: str, filename: str, timestamp: datetime) -> None:
        """POST to configured webhooks.  All exceptions are caught and logged."""
        if config.N8N_WEBHOOK_URL:
            try:
                async with httpx.AsyncClient() as client:
                    await client.post(
                        config.N8N_WEBHOOK_URL,
                        json={
                            "document_id": doc_id,
                            "filename": filename,
                            "timestamp": timestamp.isoformat(),
                        },
                    )
            except Exception as exc:  # noqa: BLE001
                _logger.error("n8n webhook failed: %s", exc)

        if config.SLACK_WEBHOOK_URL:
            try:
                async with httpx.AsyncClient() as client:
                    await client.post(
                        config.SLACK_WEBHOOK_URL,
                        json={"text": f"New doc: {filename}"},
                    )
            except Exception as exc:  # noqa: BLE001
                _logger.error("Slack webhook failed: %s", exc)


notifier = Notifier()
