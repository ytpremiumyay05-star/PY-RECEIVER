import asyncio
from pyrogram import Client, filters
from pyrogram.types import Message
from pyrogram.errors import SessionPasswordNeeded

from config import config
from database import db

login_state = {}


@Client.on_message(filters.command("login"))
async def login_handler(client: Client, message: Message):
    await message.reply_text(
        "📱 Send your phone number with country code (e.g. `+8801XXXXXXXXX`).\n"
        "Send `/cancel` to abort."
    )
    login_state[message.from_user.id] = {"step": "phone"}


@Client.on_message(filters.command("cancel"))
async def cancel_login(client: Client, message: Message):
    login_state.pop(message.from_user.id, None)
    await message.reply_text("❌ Login cancelled.")


@Client.on_message(
    filters.text
    & ~filters.command(
        ["login", "logout", "cancel", "start", "getotp", "stats", "healthcheck", "search", "admin"]
    )
)
async def login_text_handler(client: Client, message: Message):
    state = login_state.get(message.from_user.id)
    if not state:
        return

    if state["step"] == "phone":
        phone = message.text.strip()
        await message.reply_text("📨 Sending OTP... Please wait.")

        app = Client(
            name="login_session",
            api_id=config.API_ID,
            api_hash=config.API_HASH,
            in_memory=True,
        )

        try:
            await app.connect()
            sent_code = await app.send_code(phone)
            login_state[message.from_user.id] = {
                "step": "otp",
                "app": app,
                "phone": phone,
                "phone_code_hash": sent_code.phone_code_hash,
            }
            await message.reply_text("✅ OTP sent. Now send the OTP code.")
        except Exception as e:
            await app.disconnect()
            login_state.pop(message.from_user.id, None)
            await message.reply_text(f"❌ Error: `{e}`")

    elif state["step"] == "otp":
        otp = message.text.strip()
        app = state["app"]
        try:
            try:
                await app.sign_in(state["phone"], state["phone_code_hash"], otp)
            except SessionPasswordNeeded:
                login_state[message.from_user.id] = {
                    "step": "password",
                    "app": app,
                    "phone": state["phone"],
                    "phone_code_hash": state["phone_code_hash"],
                }
                await message.reply_text("🔒 Two-Step Verification enabled. Send your password.")
                return

            session_string = await app.export_session_string()
            me = await app.get_me()
            user_name = me.username or me.first_name or "Unknown"

            await db.add_session(
                user_id=me.id,
                user_name=user_name,
                string_session=session_string,
                phone_number=state["phone"],
            )
            await app.disconnect()
            login_state.pop(message.from_user.id, None)
            await message.reply_text(
                f"✅ Session saved!\n👤 {user_name}\n📱 {state['phone']}"
            )
        except Exception as e:
            await app.disconnect()
            login_state.pop(message.from_user.id, None)
            await message.reply_text(f"❌ Invalid OTP: `{e}`")

    elif state["step"] == "password":
        password = message.text.strip()
        app = state["app"]
        try:
            await app.check_password(password)
            session_string = await app.export_session_string()
            me = await app.get_me()
            user_name = me.username or me.first_name or "Unknown"

            await db.add_session(
                user_id=me.id,
                user_name=user_name,
                string_session=session_string,
                phone_number=state["phone"],
            )
            await app.disconnect()
            login_state.pop(message.from_user.id, None)
            await message.reply_text(
                f"✅ Session saved!\n👤 {user_name}\n📱 {state['phone']}"
            )
        except Exception as e:
            await app.disconnect()
            login_state.pop(message.from_user.id, None)
            await message.reply_text(f"❌ Invalid password: `{e}`")


@Client.on_message(filters.command("logout"))
async def logout_handler(client: Client, message: Message):
    await db.delete_session(message.from_user.id)
    await message.reply_text("✅ Your sessions have been deleted.")
