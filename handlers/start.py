from pyrogram import Client, filters

@Client.on_message(filters.command("start"))
async def start_handler(client, message):
    await message.reply_text("✅ Bot is working! Hello from start handler.")
