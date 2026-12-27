from pyrogram import Client, filters
from pyrogram.types import Message
from config import config


@Client.on_message(filters.command("start") & filters.user(config.ADMIN_ID))
async def start_handler(client: Client, message: Message):
    text = (
        "🔐 **OTP Manager Bot**\n\n"
        "আপনার জন্য উপলব্ধ কমান্ডগুলো:\n\n"
        "• `/login` — নতুন Telegram অ্যাকাউন্ট যোগ করুন\n"
        "• `/logout` — বর্তমান সেশন মুছে ফেলুন\n"
        "• `/getotp` — সব অ্যাকাউন্ট দেখুন ও OTP আনুন\n"
        "• `/stats` — সেশনের পরিসংখ্যান\n"
        "• `/healthcheck` — সব সেশন যাচাই করুন\n"
        "• `/search <query>` — ফোন/নাম দিয়ে খুঁজুন\n\n"
        "⚠️ শুধু অ্যাডমিন এই বট ব্যবহার করতে পারবেন।"
    )
    await message.reply_text(text)
