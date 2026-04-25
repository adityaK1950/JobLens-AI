"""Telegram bot for DocMind AI — async, using python-telegram-bot v21."""

import asyncio
import os

import httpx
from dotenv import load_dotenv
from telegram import Update
from telegram.constants import ChatAction
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

load_dotenv()

TELEGRAM_BOT_TOKEN: str = os.environ["TELEGRAM_BOT_TOKEN"]
BACKEND_URL: str = os.getenv("BACKEND_URL", "http://localhost:8000")

# Per-chat state: chat_id -> document_id
_active_docs: dict[int, str] = {}

_POLL_INTERVAL = 2  # seconds between status polls
_POLL_TIMEOUT = 60  # max seconds to wait for processing


# ── Helpers ───────────────────────────────────────────────────────────────────

async def _poll_until_ready(document_id: str) -> tuple[str, str | None]:
    """Poll document status until ready/failed or timeout.

    Returns (status, summary_text | None).
    """
    deadline = asyncio.get_event_loop().time() + _POLL_TIMEOUT
    async with httpx.AsyncClient(base_url=BACKEND_URL) as client:
        while asyncio.get_event_loop().time() < deadline:
            resp = await client.get(f"/documents/{document_id}/status")
            resp.raise_for_status()
            status = resp.json()["status"]

            if status == "ready":
                summary_resp = await client.get(f"/documents/{document_id}/summary")
                summary_resp.raise_for_status()
                data = summary_resp.json()
                lines = [data.get("summary", "")]
                key_points = data.get("key_points", [])
                if key_points:
                    lines.append("\nKey points:")
                    lines.extend(f"• {p}" for p in key_points)
                return "ready", "\n".join(lines)

            if status == "failed":
                return "failed", None

            await asyncio.sleep(_POLL_INTERVAL)

    return "timeout", None


# ── Handlers ──────────────────────────────────────────────────────────────────

async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Send a welcome message explaining how to use the bot."""
    await update.message.reply_text(
        "👋 Welcome to DocMind AI!\n\n"
        "Here's how to use me:\n"
        "1. Send me a PDF file and I'll process it.\n"
        "2. Once it's ready, ask me anything about the document.\n"
        "3. Use /clear to remove the active document and start fresh.\n\n"
        "Go ahead — upload a PDF to get started!"
    )


async def cmd_clear(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Clear the active document for this chat."""
    chat_id = update.effective_chat.id
    if chat_id in _active_docs:
        del _active_docs[chat_id]
        await update.message.reply_text("✅ Active document cleared. Upload a new PDF to continue.")
    else:
        await update.message.reply_text("No active document to clear.")


async def handle_document(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle an uploaded file: validate, upload to backend, poll for result."""
    doc = update.message.document
    chat_id = update.effective_chat.id

    # Only accept PDFs
    if doc.mime_type != "application/pdf":
        await update.message.reply_text(
            "❌ Only PDF files are supported. Please upload a .pdf file."
        )
        return

    await update.message.reply_text("📄 Uploading your PDF, please wait…")

    # Download file bytes from Telegram
    tg_file = await context.bot.get_file(doc.file_id)
    file_bytes = await tg_file.download_as_bytearray()

    # POST to backend
    async with httpx.AsyncClient(base_url=BACKEND_URL) as client:
        try:
            resp = await client.post(
                "/documents",
                files={"file": (doc.file_name or "upload.pdf", bytes(file_bytes), "application/pdf")},
            )
            resp.raise_for_status()
        except httpx.HTTPError as exc:
            await update.message.reply_text(f"❌ Upload failed: {exc}")
            return

    document_id = resp.json()["document_id"]
    _active_docs[chat_id] = document_id

    await update.message.reply_text("⏳ Processing your document… (this may take up to 60 seconds)")

    status, summary = await _poll_until_ready(document_id)

    if status == "ready":
        await update.message.reply_text(f"✅ Document ready!\n\n{summary}")
    elif status == "failed":
        await update.message.reply_text("❌ Document processing failed. Please try uploading again.")
        del _active_docs[chat_id]
    else:
        await update.message.reply_text(
            "⏰ Processing is taking longer than expected. "
            "Try asking a question in a moment — it may still complete."
        )


async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle a plain text message as a question about the active document."""
    chat_id = update.effective_chat.id
    question = update.message.text

    if chat_id not in _active_docs:
        await update.message.reply_text(
            "📂 No document loaded. Please upload a PDF first."
        )
        return

    document_id = _active_docs[chat_id]

    # Show typing indicator while waiting
    await context.bot.send_chat_action(chat_id=chat_id, action=ChatAction.TYPING)

    async with httpx.AsyncClient(base_url=BACKEND_URL) as client:
        try:
            resp = await client.post(
                f"/documents/{document_id}/chat",
                json={"question": question},
            )
            resp.raise_for_status()
        except httpx.HTTPStatusError as exc:
            if exc.response.status_code == 409:
                await update.message.reply_text(
                    "⏳ Document is still processing. Please wait a moment and try again."
                )
            else:
                await update.message.reply_text(f"❌ Error: {exc.response.text}")
            return
        except httpx.HTTPError as exc:
            await update.message.reply_text(f"❌ Request failed: {exc}")
            return

    answer = resp.json().get("answer", "No answer returned.")
    await update.message.reply_text(answer)


# ── Entry point ───────────────────────────────────────────────────────────────

def run_bot() -> None:
    """Build and run the Telegram bot."""
    app = (
        Application.builder()
        .token(TELEGRAM_BOT_TOKEN)
        .build()
    )

    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("clear", cmd_clear))
    app.add_handler(MessageHandler(filters.Document.ALL, handle_document))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))

    app.run_polling()


if __name__ == "__main__":
    run_bot()
