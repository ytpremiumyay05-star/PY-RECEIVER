import asyncio
from aiohttp import web
from pyrogram import Client, idle
from pyrogram.errors import FloodWait

from config import config
from utils.logger import setup_logger

logger = setup_logger()

# ---------------------------------------------------------
# হ্যান্ডলারগুলো app তৈরির আগেই ইমপোর্ট করতে হবে,
# যাতে Pyrogram-এর ডিসপ্যাচারে এগুলো রেজিস্টার হয়।
# ---------------------------------------------------------
import handlers.start
import handlers.getotp
import handlers.callbacks
import generate

# Pyrogram client
app = Client(
    name="otp_manager_bot",
    api_id=config.API_ID,
    api_hash=config.API_HASH,
    bot_token=config.BOT_TOKEN,
    in_memory=True,
)


# aiohttp web server (Render health check)
async def health(request):
    return web.Response(text="OK")


async def restart(request):
    return web.Response(text="Restarting...")


async def start_web_server():
    web_app = web.Application()
    web_app.router.add_get("/", health)
    web_app.router.add_get("/ping", health)
    web_app.router.add_get("/restart", restart)

    runner = web.AppRunner(web_app)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", config.PORT)
    await site.start()
    logger.info(f"🌐 Web server started on port {config.PORT}")


async def run_bot():
    await start_web_server()

    while True:
        try:
            await app.start()
            logger.info("🤖 Bot started successfully")
            break
        except FloodWait as e:
            wait_time = e.value
            logger.warning(
                f"⏳ FloodWait: waiting {wait_time} seconds ({wait_time/60:.1f} min)"
            )
            await asyncio.sleep(wait_time + 10)

    await idle()


if __name__ == "__main__":
    asyncio.run(run_bot())
