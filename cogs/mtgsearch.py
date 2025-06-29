# cogs/mtgsearch.py
import discord
from discord.ext import commands
import aiohttp


class MTGSearch(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="mtg")
    async def mtg_card(self, ctx, *, card_name: str):
        """Search for a Magic: The Gathering card by name using Scryfall."""
        url = f"https://api.scryfall.com/cards/named?fuzzy={card_name}"
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as resp:
                if resp.status != 200:
                    await ctx.send("❌ Could not find that card.")
                    return
                data = await resp.json()

        embed = discord.Embed(
            title=data["name"],
            url=data["scryfall_uri"],
            description=data.get("oracle_text", "No rules text available."),
            color=discord.Color.blurple(),
        )

        if "image_uris" in data:
            embed.set_image(url=data["image_uris"]["normal"])

        embed.set_footer(
            text=f"Set: {data['set_name']} | Rarity: {data['rarity'].capitalize()}"
        )

        await ctx.send(embed=embed)


# ✅ async setup function required for extensions in discord.py 2.x+
async def setup(bot):
    await bot.add_cog(MTGSearch(bot))
