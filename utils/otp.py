import re
import asyncio
from pyrogram import Client
from pyrogram.errors import (
    SessionRevoked,
    AuthKeyUnregistered,
    UserDeactivated,
    AuthKeyInvalid,
    UserDeactivatedBan,
)


# 777000 (Telegram official) থেকে আসা মেসেজে OTP খোঁজার প্যাটার্ন
OTP_PATTERNS = [
    r"Login code:\s*(\d{4,6})",
    r"Your Telegram code:\s*(\d{4,6})",
    r"Confirmation code:\s*(\d{4,6})",
    r"Two-step verification code:\s*(\d{4,6})",
    r"code[:\s]+(\d{4,6})",
]


def extract_otp(text: str):
    """মেসেজ টেক্সট থেকে OTP বের করে, না পেলে None"""
    if not text:
        return None
    for pattern in OTP_PATTERNS:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return match.group(1)
    return None


async def fetch_otp(api_id, api_hash, session_string, last_message_id=0):
    """
    সেশন কানেক্ট করে 777000 থেকে সর্বশেষ মেসেজ পড়ে।
    রিটার্ন: (status, otp, full_text, message_id)
      status = "new" | "no_new" | "error"
    """
    app = Client(
        name="otp_temp_session",
        api_id=api_id,
        api_hash=api_hash,
        session_string=session_string,
        in_memory=True,
    )

    try:
        await app.connect()

        # সর্বশেষ মেসেজ নাও 777000 থেকে
        messages = []
        async for msg in app.get_chat_history(777000, limit=1):
            messages.append(msg)

        if not messages:
            return ("no_new", None, None, last_message_id)

        msg = messages[0]

        # আগেরবার দেখা মেসেজের চেয়ে নতুন কি না
        if msg.id <= last_message_id:
            return ("no_new", None, None, last_message_id)

        otp = extract_otp(msg.text or msg.caption or "")
        return ("new", otp, msg.text or msg.caption or "", msg.id)

    except (
        SessionRevoked,
        AuthKeyUnregistered,
        UserDeactivated,
        AuthKeyInvalid,
        UserDeactivatedBan,
    ) as e:
        return ("dead", None, str(e), last_message_id)

    except Exception as e:
        return ("error", None, str(e), last_message_id)

    finally:
        try:
            await app.disconnect()
        except Exception:
            pass


async def check_session_alive(api_id, api_hash, session_string):
    """সেশন জীবিত কি না যাচাই করে — True/False"""
    app = Client(
        name="health_session",
        api_id=api_id,
        api_hash=api_hash,
        session_string=session_string,
        in_memory=True,
    )
    try:
        await app.connect()
        await app.get_me()
        return True
    except Exception:
        return False
    finally:
        try:
            await app.disconnect()
        except Exception:
            pass
