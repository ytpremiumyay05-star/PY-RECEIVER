
import asyncio


def main():
    # Create the event loop first
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    try:
        # Import bot only after setting the event loop
        from bot import run_bot

        loop.run_until_complete(run_bot())

    except KeyboardInterrupt:
        pass

    finally:
        loop.run_until_complete(loop.shutdown_asyncgens())
        loop.close()


if __name__ == "__main__":
    main()
