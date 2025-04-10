import asyncio
import logging
import logging.handlers
import os
import sys

import discord
from discord.ext import commands
from dotenv import load_dotenv

from db import Database

# load .env file
load_dotenv()

# bot vars
cogs = ["cogs.basiccommands", "cogs.musicplayer", "cogs.misc"]
token = os.getenv("DISCORD_TOKEN")
prefix = os.getenv("DISCORD_PREFIX")

# log formatter
dt_fmt = "%Y-%m-%d %H:%M:%S"
formatter = logging.Formatter(
    "[{asctime}] [{levelname:<8}] {name}: {message}", dt_fmt, style="{"
)
# File handler for logs
file_handler = logging.FileHandler(filename="logs/echoknight.log" , encoding="utf-8" , mode="w")
file_handler.setFormatter(formatter)

# Stream Handler - Logs internal logging to console
stream_handler = logging.StreamHandler(sys.stdout)
stream_handler.setFormatter(formatter)
logging.getLogger().addHandler(stream_handler)

# Apply handlers
logging.basicConfig(level=logging.INFO , handlers=[file_handler , stream_handler])


class Bot(commands.Bot):
    def __init__(self) -> None:
        intents = discord.Intents.default()
        intents.message_content = True
        intents.members = True
        intents.voice_states = True

        self.db = Database()

        discord.utils.setup_logging(
            handler=file_handler , formatter=formatter , level=logging.INFO
        )
        super().__init__(command_prefix=prefix, intents=intents, help_command=None)

    async def setup_hook(self) -> None:
        """Run setup before bot fully initializes"""
        await self.db.setup()
        # Load cogs
        for cog in cogs:
            await self.load_extension(cog)
            print(f"Loaded {cog}")
            logging.info(f"Loaded {cog}")

    async def on_ready(self) -> None:
        logging.info(f"logged in as {self.user} | {self.user.id}")
        print(f"Bot connected as {self.user} | {self.user.id} ")


bot = Bot()


async def main() -> None:
    async with bot:
        await bot.start(token)


asyncio.run(main())
