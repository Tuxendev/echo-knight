import logging
import os

import httpx
from discord.ext import commands

from modules.ai import AI


class AIcom(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.ai = AI()

    async def cog_load(self) -> None:
        try:
            status = httpx.get(os.getenv("AI_HOST"))
            if status.status_code == 200:
                logging.info("LLM server is online and responding to requests")
            else:
                logging.error(
                    f"LLM server returned a non-successful status code - {status.status_code}"
                )
        except httpx.HTTPStatusError as e:
            logging.error(f"HTTP error: {e.response.status_code} - {e.response.text}")
            return
        except httpx.RequestError as e:
            logging.error(f"Network error: {e}")
            return
        except Exception as e:
            logging.error(f"Unexpected error has occurred: {e}")
            return

    @commands.command()
    async def ask(self, ctx: commands.Context, *, user_message) -> None:
        await ctx.send('Prompt sent -- Awaiting response...')
        query = await self.ai.ai_query(user_message)

        if query:
            await ctx.send(query)


async def setup(bot):
    await bot.add_cog(AIcom(bot))
