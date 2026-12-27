import asyncio
from pyrogram import Client
from pyrogram.types import CallbackQuery

from config import config
from database import db
from utils.otp import fetch_otp
from utils.paginator import build_accounts_keyboard


@Client.on_callback_query()
async def callback_handler(client: Client, query: CallbackQuery):
    # শুধু অ্যাডমিন
    if query.from_user.id != config.ADMIN_ID:
        await query.answer("⛔ You are not authorized.", show_alert=True)
        return

    data = query.data

    # পেজিনেশন
    if data.startswith("page:"):
        page = int(data.split(":")[1])
        sessions = await db.get_all_sessions()
        keyboard = build_accounts_keyboard(sessions, page=page)
        await query.message.edit_reply_markup(reply_markup=keyboard)
        await query.answer()
        return

    if data == "noop":
        await query.answer()
        return

    # নির্দিষ্ট অ্যাকাউন্টের OTP
    if data.startswith("otp:"):
        session_id = data.split(":", 1)[1]
        await query.answer("🔄 Fetching OTP...")
        await _fetch_and_send(query.message, session_id)
        return

    # Refresh OTP
    if data == "refresh_otp":
        await query.answer("🔄 Refreshing...")
        await query.message.edit_text(
            "🔄 Refreshing OTP list...",
        )
        sessions = await db.get_all_sessions()
        if not sessions:
            await query.message.edit_text("❌ No accounts saved.")
            return
        keyboard = build_accounts_keyboard(sessions, page=0)
        await query.message.edit_text(
            f"📋 **Saved Accounts** ({len(sessions)} total)\nSelect an account:",
            reply_markup=keyboard,
        )
        return

    # Search প্রম্পট
    if data == "search_prompt":
        await query.answer()
        await query.message.reply_text("🔍 Use `/search <phone or username>` to search.")
        return

    # Stats
    if data == "stats":
        stats = await db.get_stats()
        await query.answer()
        await query.message.reply_text(
            "📊 **Session Statistics**\n\n"
            f"• Total: {stats['total']}\n"
            f"• Active: {stats['active']}\n"
            f"• Invalid: {stats['invalid']}\n"
            f"• Dead: {stats['dead']}"
        )
        return

    # Healthcheck
    if data == "healthcheck":
        await query.answer("🏥 Running health check...")
        sessions = await db.get_all_sessions()
        if not sessions:
            await query.message.reply_text("❌ No accounts saved.")
            return

        dead_count = 0
        for s in sessions:
            alive = await db  # placeholder
            # utils.otp থেকে check_session_alive ইমপোর্ট করলে নিচের মতো:
            from utils.otp import check_session_alive
            alive = await check_session_alive(
                config.API_ID, config.API_HASH, s["string_session"]
            )
            if not alive:
                await db.set_status(str(s["_id"]), "dead")
                dead_count += 1

        await query.message.reply_text(
            f"✅ **Health Check Complete**\n\n"
            f"• Checked: {len(sessions)}\n"
            f"• Dead: {dead_count}"
        )
        return


async def _fetch_and_send(message, session_id: str):
    """একটি নির্দিষ্ট সেশনের OTP এনে মেসেজে পাঠায়"""
    s = await db.get_session(session_id)
    if not s:
        await message.reply_text("❌ Session not found.")
        return

    status, otp, full_text, msg_id = await fetch_otp(
        config.API_ID,
        config.API_HASH,
        s["string_session"],
        s.get("last_message_id", 0),
    )

    if status == "new":
        await db.update_last_message(session_id, msg_id)
        text = f"📱 **{s['phone_number']}**\n\n"
        if otp:
            text += f"🔑 **OTP:** `{otp}`\n\n"
        text += f"📩 **Full message:**\n{full_text}"

        sent = await message.reply_text(text)
        if config.OTP_AUTO_DELETE > 0:
            await asyncio.sleep(config.OTP_AUTO_DELETE)
            try:
                await sent.delete()
            except Exception:
                pass

    elif status == "no_new":
        await message.reply_text(
            f"📱 **{s['phone_number']}**\n\n"
            "✅ No new OTP. Last message already checked."
        )

    elif status == "dead":
        await db.set_status(session_id, "dead")
        await message.reply_text(
            f"📱 **{s['phone_number']}**\n\n"
            "❌ Session is dead. Please re-login with /login."
        )

    else:
        await message.reply_text(
            f"📱 **{s['phone_number']}**\n\n"
            f"⚠️ Error fetching OTP:\n`{full_text}`"
        )
