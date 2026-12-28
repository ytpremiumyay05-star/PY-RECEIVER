
import logging

from pyrogram import filters
from pyrogram.types import Message

from client import app
from config import config

logger = logging.getLogger(__name__)


# Debug handler: logs incoming messages without exposing their contents
@app.on_message(
    filters.all,
    group=-1
)
async def debug_all_messages(client, message: Message):
    logger.info(
        "UPDATE RECEIVED | Chat ID: %s | Message ID: %s | Type: %s",
        message.chat.id,
        message.id,
        message.chat.type
    )


# START COMMAND
@app.on_message(
    filters.command("start") & filters.private
)
async def start_handler(client, message: Message):

    try:
        logger.info(
            "START COMMAND RECEIVED | User ID: %s",
            message.from_user.id if message.from_user else "Unknown"
        )

        await client.send_chat_action(
            message.chat.id,
            "typing"
        )

        is_admin = (
            message.from_user is not None
            and message.from_user.id == config.ADMIN_ID
        )

        text = (
            "🔐 **OTP Manager Bot**\n\n"
            "━━━━━━━━━━━━━━━━━━\n"
            "📌 **Available Commands**\n"
            "━━━━━━━━━━━━━━━━━━\n\n"
            "🔑 `/login` — Add a new Telegram account\n"
            "🚪 `/logout` — Remove your current session\n"
            "📩 `/getotp` — Show accounts and fetch OTPs\n"
            "📊 `/stats` — Session statistics\n"
            "🩺 `/healthcheck` — Verify all sessions\n"
            "🔎 `/search <query>` — Search accounts\n"
        )

        if is_admin:
            text += (
                "\n━━━━━━━━━━━━━━━━━━\n"
                "🛡️ **Admin Commands**\n"
                "━━━━━━━━━━━━━━━━━━\n\n"
                "⚙️ `/admin` — Open admin tools\n"
            )

        text += (
            "\n━━━━━━━━━━━━━━━━━━\n"
            "⚠️ Use responsibly."
        )

        await message.reply_text(
            text,
            quote=True
        )

        logger.info(
            "START RESPONSE SENT | User ID: %s",
            message.from_user.id if message.from_user else "Unknown"
        )

    except Exception:
        logger.exception("Start handler failed")

        try:
            await message.reply_text(
                "❌ Something went wrong. Please try again later."
            )
        except Exception:
            logger.exception("Failed to send start error response")


# ADMIN COMMAND
@app.on_message(
    filters.command("admin") & filters.private
)
async def admin_handler(client, message: Message):

    try:
        if (
            message.from_user is None
            or message.from_user.id != config.ADMIN_ID
        ):
            await message.reply_text(
                "⛔ You are not authorized to access admin tools."
            )
            return

        await client.send_chat_action(
            message.chat.id,
            "typing"
        )

        await message.reply_text(
            "🛡️ **Admin Control Panel**\n\n"
            "━━━━━━━━━━━━━━━━━━\n"
            "📊 **Management Commands**\n"
            "━━━━━━━━━━━━━━━━━━\n\n"
            "📈 `/stats` — Session statistics\n"
            "🩺 `/healthcheck` — Verify all sessions\n"
            "🚪 `/logout` — Delete sessions\n"
            "🔎 `/search <query>` — Search accounts\n\n"
            "━━━━━━━━━━━━━━━━━━\n"
            "🔐 Admin access verified."
        )

        logger.info(
            "ADMIN COMMAND EXECUTED | User ID: %s",
            message.from_user.id
        )

    except Exception:
        logger.exception("Admin handler failed")

        try:
            await message.reply_text(
                "❌ Admin command failed. Please try again."
            )
        except Exception:
            logger.exception("Failed to send admin error response")
