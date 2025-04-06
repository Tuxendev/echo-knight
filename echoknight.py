# main python imports
import asyncio

import logging
import logging.handlers
import os

# DB Imports
from db import Database

# discord imports
import discord
from discord.ext import commands
from dotenv import load_dotenv

# load env
load_dotenv()

# Var
cogs = ["cogs.basiccommands", "cogs.musicplayer", "cogs.misc"]
token = os.getenv("DISCORD_TOKEN")
prefix = os.getenv("DISCORD_PREFIX")


# logging setup
handler = logging.FileHandler(filename="discord.log", encoding="utf-8", mode="w")
dt_fmt = "%Y-%m-%d %H:%M:%S"
formatter = logging.Formatter(
    "[{asctime}] [{levelname:<8}] {name}: {message}", dt_fmt, style="{"
)


class Bot(commands.Bot):
    def __init__(self) -> None:
        intents = discord.Intents.default()
        intents.message_content = True
        intents.members = True
        intents.voice_states = True

        self.db = Database()

        discord.utils.setup_logging(
            handler=handler, formatter=formatter, level=logging.INFO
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
