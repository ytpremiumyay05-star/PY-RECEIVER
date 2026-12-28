
import asyncio
import logging

from aiohttp import web
from pyrogram import idle
from pyrogram.errors import FloodWait

from config import config
from client import app
from utils.logger import setup_logger

logger = setup_logger()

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

    logger.info("Web server started on port %s", config.PORT)

    return runner


async def run_bot():
    runner = None
    started = False

    try:
        runner = await start_web_server()

        while True:
            try:
                await app.start()
                started = True
                break

            except FloodWait as e:
                logger.warning(
                    "FloodWait: waiting %s seconds",
                    e.value
                )
                await asyncio.sleep(e.value + 5)

        me = await app.get_me()

        logger.info(
            "Bot started successfully | Username: @%s | ID: %s",
            me.username,
            me.id
        )

        await idle()

    except Exception:
        logger.exception("Bot runtime error")
        raise

    finally:
        if started and app.is_connected:
            try:
                await app.stop()
                logger.info("Bot stopped successfully")
            except Exception:
                logger.exception("Bot shutdown error")

        if runner:
            await runner.cleanup()


if __name__ == "__main__":
    asyncio.run(run_bot())
