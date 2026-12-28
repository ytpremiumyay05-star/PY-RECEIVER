import re
import uuid

from pyrogram import Client
from pyrogram.errors import (
    SessionRevoked,
    AuthKeyUnregistered,
    UserDeactivated,
    AuthKeyInvalid,
    UserDeactivatedBan,
)


# Telegram অফিসিয়াল OTP চ্যাট আইডি
OTP_CHAT_IDS = (777000, 42777)

# OTP খোঁজার প্যাটার্ন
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
    সেশন কানেক্ট করে 777000 ও 42777 থেকে সর্বশেষ মেসেজ পড়ে।
    রিটার্ন: (status, otp, full_text, message_id)
      status = "new" | "no_new" | "dead" | "error"
    """
    session_name = f"otp_temp_{uuid.uuid4().hex[:8]}"

    app = Client(
        name=session_name,
        api_id=api_id,
        api_hash=api_hash,
        session_string=session_string,
        in_memory=True,
    )

    try:
        await app.connect()

        latest_msg = None
        latest_chat = None

        for chat_id in OTP_CHAT_IDS:
            try:
                async for msg in app.get_chat_history(chat_id, limit=1):
                    if latest_msg is None or msg.id > latest_msg.id:
                        latest_msg = msg
                        latest_chat = chat_id
            except Exception:
                # এই চ্যাটে মেসেজ না থাকলে বা অ্যাক্সেস না থাকলে এগিয়ে যাও
                continue

        if latest_msg is None:
            return ("no_new", None, None, last_message_id)

        # আগেরবার দেখা মেসেজের চেয়ে নতুন কি না
        if last_message_id and latest_msg.id <= last_message_id:
            return ("no_new", None, None, last_message_id)

        text = latest_msg.text or latest_msg.caption or ""
        otp = extract_otp(text)
        return ("new", otp, text, latest_msg.id)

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
    session_name = f"health_{uuid.uuid4().hex[:8]}"

    app = Client(
        name=session_name,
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
