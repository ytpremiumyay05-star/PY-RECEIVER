from pyrogram import Client, filters
from pyrogram.types import Message
from config import config


@Client.on_message(filters.command("start") & filters.private)
async def start_handler(client: Client, message: Message):
    # Typing indicator দেখাও
    await client.send_chat_action(message.chat.id, "typing")

    is_admin = message.from_user.id == config.ADMIN_ID
    text = (
        "🔐 **OTP Manager Bot**\n\n"
        "Available commands:\n\n"
        "• `/login` — Add a new Telegram account\n"
        "• `/logout` — Remove your current session\n"
        "• `/getotp` — Show all accounts and fetch OTPs\n"
        "• `/stats` — Session statistics\n"
        "• `/healthcheck` — Verify all sessions\n"
        "• `/search <query>` — Search by phone/username\n"
    )
    if is_admin:
        text += "\n🛡️ Admin commands:\n• `/admin` — Open admin tools\n"
    text += "\n⚠️ Use responsibly."
    await message.reply_text(text)


@Client.on_message(filters.command("admin") & filters.private)
async def admin_handler(client: Client, message: Message):
    await client.send_chat_action(message.chat.id, "typing")

    if message.from_user.id != config.ADMIN_ID:
        await message.reply_text("⛔ You are not authorized.")
        return

    await message.reply_text(
        "🛡️ **Admin Tools**\n\n"
        "• `/stats` — Session statistics\n"
        "• `/healthcheck` — Verify all sessions\n"
        "• `/logout` — Delete all sessions\n"
        "• `/search <query>` — Search accounts\n"
    )
