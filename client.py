from pyrogram import Client
from config import config

app = Client(
    name="otp_manager_bot",
    api_id=config.API_ID,
    api_hash=config.API_HASH,
    bot_token=config.BOT_TOKEN,
    in_memory=True,
)
