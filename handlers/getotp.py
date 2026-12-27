from pyrogram import Client, filters
from pyrogram.types import Message

from config import config
from database import db
from utils.paginator import build_accounts_keyboard
from utils.otp import check_session_alive


@Client.on_message(filters.command("getotp") & filters.user(config.ADMIN_ID))
async def getotp_handler(client: Client, message: Message):
    sessions = await db.get_all_sessions()
    if not sessions:
        await message.reply_text("❌ No accounts saved. Use /login to add one.")
        return

    keyboard = build_accounts_keyboard(sessions, page=0)
    await message.reply_text(
        f"📋 **Saved Accounts** ({len(sessions)} total)\nSelect an account to fetch OTP:",
        reply_markup=keyboard,
    )


@Client.on_message(filters.command("stats") & filters.user(config.ADMIN_ID))
async def stats_handler(client: Client, message: Message):
    stats = await db.get_stats()
    text = (
        "📊 **Session Statistics**\n\n"
        f"• Total: {stats['total']}\n"
        f"• Active: {stats['active']}\n"
        f"• Invalid: {stats['invalid']}\n"
        f"• Dead: {stats['dead']}"
    )
    await message.reply_text(text)


@Client.on_message(filters.command("search") & filters.user(config.ADMIN_ID))
async def search_handler(client: Client, message: Message):
    if len(message.command) < 2:
        await message.reply_text("Usage: `/search <phone or username>`")
        return

    query = " ".join(message.command[1:])
    results = await db.search_sessions(query)

    if not results:
        await message.reply_text(f"🔍 No accounts found for `{query}`.")
        return

    keyboard = build_accounts_keyboard(results, page=0)
    await message.reply_text(
        f"🔍 **Search Results** for `{query}` ({len(results)} found):",
        reply_markup=keyboard,
    )


@Client.on_message(filters.command("healthcheck") & filters.user(config.ADMIN_ID))
async def healthcheck_handler(client: Client, message: Message):
    sessions = await db.get_all_sessions()
    if not sessions:
        await message.reply_text("❌ No accounts saved.")
        return

    status_msg = await message.reply_text("🏥 Checking all sessions... Please wait.")
    dead_count = 0

    for s in sessions:
        alive = await check_session_alive(
            config.API_ID, config.API_HASH, s["string_session"]
        )
        if not alive:
            await db.set_status(str(s["_id"]), "dead")
            dead_count += 1

    await status_msg.edit_text(
        f"✅ **Health Check Complete**\n\n"
        f"• Checked: {len(sessions)}\n"
        f"• Dead: {dead_count}"
    )
