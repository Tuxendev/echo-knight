import datetime
import logging
import os
import platform

import discord
from discord.ext import commands


class BasicCommands(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        # self.db = bot.db

    @commands.command()
    async def ping(self, ctx):
        """Sends a message with the bot's latency in ms in the channel where the command is invoked"""
        p_embed = discord.Embed(
            title="Current Ping",
            color=discord.Color.blurple(),
            timestamp=datetime.datetime.now(),
        )
        p_embed.add_field(name="", value=f"{round(self.bot.latency * 1000)} ms")
        await ctx.send(embed=p_embed)

    @commands.command()
    async def restart(self, ctx):
        """Restarts bot - requires at least server_admin = True"""
        if await self.db.is_server_admin(ctx.author.id):
            await ctx.send("Bot is restarting...")
            logging.warning(
                f"Bot restart command invoked by authorized user {ctx.author.name}"
            )
            await self.bot.close()
        else:
            await ctx.send("You are not authorized to invoke this command")
            logging.error(
                f"Restart command was invoked but user {ctx.author.name} was unauthorized"
            )

    @commands.command()
    async def about(self, ctx):
        """Displays info about the bot"""
        bi_embed = discord.Embed(
            title="Echo Knight Discord Bot",
            description="A multi-function discord bot created by Tuxmasku",
            color=discord.Color.blurple(),
            timestamp=datetime.datetime.now(),
            url="https://github.com/Tuxendev",
        )
        bi_embed.set_footer(text=f"Powered by discord.py ver: {discord.__version__}.")
        bi_embed.add_field(
            name="Bot Version", value=os.getenv("BOT_VERSION"), inline=True
        )
        bi_embed.add_field(
            name="Python Version", value=platform.python_version(), inline=True
        )
        await ctx.send(embed=bi_embed)

    @commands.command()
    async def help(self, ctx):
        help_embed = discord.Embed(
            title="Echo Knight Bot Help",
            description="Below are a list of commands for the bot and their descriptions",
        )
        help_embed.add_field(
            name="__General Commands__",
            value="`!ping` - Displays latency to discord servers in milliseconds\n"
            "`!help` - Shows information about this command\n"
            "`!about` - Displays version and author info",
            inline=False,
        )
        help_embed.add_field(
            name="__Audio__",
            value='`!play` - plays audio based on query i.e. "!play Terran 3" without quotes\n'
            "`!pause` - pauses current audio stream\n`!resume` - resumes current audio stream"
            "\n`!skip` - skips to next track in queue\n`!queue` - displays current queue"
            "\n`!nowplaying` - displays info on current track"
            "\n`!stop` - clears queue and disconnects bot from channel",
            inline=False,
        )
        help_embed.add_field(
            name="Miscellaneous", value="`!slap` - Party like its 1995", inline=False
        )
        await ctx.send(embed=help_embed)


async def setup(bot):
    await bot.add_cog(BasicCommands(bot))
