import os
from dotenv import load_dotenv

# .env ফাইল লোড করো (লোকালি চালানোর জন্য)
load_dotenv()


class Config:
    # Telegram API
    API_ID = int(os.environ.get("API_ID", "0"))
    API_HASH = os.environ.get("API_HASH", "")
    BOT_TOKEN = os.environ.get("BOT_TOKEN", "")
    ADMIN_ID = int(os.environ.get("ADMIN_ID", "0"))

    # MongoDB
    DB_URI = os.environ.get("DB_URI", "")
    DB_NAME = os.environ.get("DB_NAME", "otp_manager")

    # Web server
    PORT = int(os.environ.get("PORT", "8080"))

    # OTP auto delete (সেকেন্ড), 0 = বন্ধ
    OTP_AUTO_DELETE = int(os.environ.get("OTP_AUTO_DELETE", "0"))


config = Config()
