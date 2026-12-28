
import asyncio
import logging

from aiohttp import web
from pyrogram import idle
from pyrogram.errors import FloodWait

from config import config
from client import app
from utils.logger import setup_logger

logger = setup_logger()

# Register all handlers before starting the client
import handlers.start
import handlers.getotp
import handlers.callbacks
import generate


async def health(request):
    return web.json_response({
        "status": "ok",
        "bot": "running"
    })


async def start_web_server():
    web_app = web.Application()

    web_app.router.add_get("/", health)
    web_app.router.add_get("/ping", health)
    web_app.router.add_get("/health", health)

    runner = web.AppRunner(web_app)
    await runner.setup()

    site = web.TCPSite(
        runner,
        "0.0.0.0",
        config.PORT
    )

    await site.start()

    logger.info(
        "Web server started on port %s",
        config.PORT
    )

    return runner


async def run_bot():
    runner = None
    bot_started = False

    try:
        # Start Render health server
        runner = await start_web_server()

        # Start Pyrogram client
        while not bot_started:
            try:
                await app.start()
                bot_started = True

            except FloodWait as e:
                wait_time = e.value

                logger.warning(
                    "FloodWait: waiting %s seconds",
                    wait_time
                )

                await asyncio.sleep(wait_time + 5)

        # Verify Telegram connection
        me = await app.get_me()

        logger.info(
            "Bot started successfully | Username: @%s | ID: %s",
            me.username,
            me.id
        )

        # Keep bot running
        await idle()

    except asyncio.CancelledError:
        logger.warning("Bot shutdown requested")
        raise

    except Exception:
        logger.exception("Bot runtime error")
        raise

    finally:
        if app.is_connected:
            await app.stop()
            logger.info("Pyrogram client stopped")

        if runner:
            await runner.cleanup()
            logger.info("Web server stopped")


if __name__ == "__main__":
    asyncio.run(run_bot())
