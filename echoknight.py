import asyncio
import logging
import logging.handlers
import os
import sys

import discord
from discord.ext import commands
from dotenv import load_dotenv

from modules.db import Database

# load .env file
load_dotenv()

# bot vars
cogs = [
    "cogs.basiccommands",
    "cogs.misc",
    "cogs.musicplayer",
    "cogs.aicom",
    "cogs.mtgsearch",
]
token = os.getenv("DISCORD_TOKEN")
prefix = os.getenv("DISCORD_PREFIX")

# log formatter
dt_fmt = "%Y-%m-%d %H:%M:%S"
formatter = logging.Formatter(
    "[{asctime}] [{levelname:<8}] {name}: {message}", dt_fmt, style="{"
)
# File handler for logs
file_handler = logging.FileHandler(
    filename="logs/echoknight.log", encoding="utf-8", mode="w"
)
file_handler.setFormatter(formatter)

# Stream Handler - Logs internal logging to console
stream_handler = logging.StreamHandler(sys.stdout)
stream_handler.setFormatter(formatter)
logging.getLogger().addHandler(stream_handler)

# Apply handlers
logging.basicConfig(level=logging.INFO, handlers=[file_handler, stream_handler])


def run_startup_sequence():
    banner = r"""   ▄████████  ▄████████    ▄█    █▄     ▄██████▄          ▄█   ▄█▄ ███▄▄▄▄    ▄█     ▄██████▄     ▄█    █▄        ███     
  ███    ███ ███    ███   ███    ███   ███    ███        ███ ▄███▀ ███▀▀▀██▄ ███    ███    ███   ███    ███   ▀█████████▄ 
  ███    █▀  ███    █▀    ███    ███   ███    ███        ███▐██▀   ███   ███ ███▌   ███    █▀    ███    ███      ▀███▀▀██ 
 ▄███▄▄▄     ███         ▄███▄▄▄▄███▄▄ ███    ███       ▄█████▀    ███   ███ ███▌  ▄███         ▄███▄▄▄▄███▄▄     ███   ▀ 
▀▀███▀▀▀     ███        ▀▀███▀▀▀▀███▀  ███    ███      ▀▀█████▄    ███   ███ ███▌ ▀▀███ ████▄  ▀▀███▀▀▀▀███▀      ███     
  ███    █▄  ███    █▄    ███    ███   ███    ███        ███▐██▄   ███   ███ ███    ███    ███   ███    ███       ███     
  ███    ███ ███    ███   ███    ███   ███    ███        ███ ▀███▄ ███   ███ ███    ███    ███   ███    ███       ███     
  ██████████ ████████▀    ███    █▀     ▀██████▀         ███   ▀█▀  ▀█   █▀  █▀     ████████▀    ███    █▀       ▄████▀   
                                                         ▀                                                                """
    logging.info("\n" + banner)

    boot_lines = [
        ">> Initializing ECHO mainframe...",
        ">> Linking neural net interface...",
        ">> Calibrating voice nodes...",
        ">> Loading audio engine v3.4.1...",
        ">> Establishing database uplink...",
        ">> Running security sweep... OK",
        ">> Activating knight protocol stack...",
        ">> Boot sequence complete....",
    ]

    for line in boot_lines:
        logging.info(line)


class Bot(commands.Bot):
    def __init__(self) -> None:
        intents = discord.Intents.default()
        intents.message_content = True
        intents.members = True
        intents.voice_states = True

        self.db = Database()

        discord.utils.setup_logging(
            handler=file_handler, formatter=formatter, level=logging.INFO
        )
        run_startup_sequence()
        super().__init__(command_prefix=prefix, intents=intents, help_command=None)

    async def setup_hook(self) -> None:
        """Run setup before bot fully initializes"""
        await self.db.setup()
        # Load cogs
        for cog in cogs:
            await self.load_extension(cog)
            logging.info(f"Loaded {cog}")

    async def on_ready(self) -> None:
        logging.info(f"Logged in as {self.user} | {self.user.id}")


# placehold defines bot shit doesn't work otherwise
bot = Bot()


# main function calls bot
async def main() -> None:
    async with bot:
        await bot.start(token)


asyncio.run(main())
