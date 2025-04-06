import discord
import random
import time

from discord.ext import commands


class Miscellaneous(commands.Cog):
    # returns user IDs for targeted commands
    def get_users(self, bot, initiator, target):
        return (
            {"id": bot.id, "nick": bot.display_name, "formatted": bot.mention},
            {
                "id": initiator.id,
                "nick": initiator.display_name,
                "formatted": "<@{}>".format(initiator.id),
            },
            {"id": target.id, "nick": target.display_name, "formatted": target.mention},
        )

    @commands.command()
    async def slap(self, ctx, *, user: discord.Member):
        # defines the 3 people involved in this madness
        bot, initiator, target = self.get_users(ctx.bot.user, ctx.message.author, user)

        # rolls dice to randomize result
        diceroll = random.randint(0, 100)

        # slapping the bot
        if target["id"] == bot["id"]:
            first_message = "{} slaps {} around a bit with a large trout 🐟💥".format(
                initiator["nick"], bot["nick"]
            )
            second_message = "Cmon {}, what did I do to you?".format(
                initiator["nick"]
            )  # no, no, no don't slap the bot
        # slapping yourself
        elif initiator["id"] == target["id"]:
            first_message = (
                "{} slaps themselves around a bit with a large trout 🐟💥".format(
                    initiator["formatted"]
                )
            )

            if diceroll > 75:
                second_message = "{}, are you ok? Why did you slap yourself?".format(
                    initiator["formatted"]
                )

            elif diceroll > 25:
                second_message = "{} stop hitting yourself!".format(
                    initiator["formatted"]
                )

            else:
                second_message = "{} stop wasting good slappin fish!".format(
                    initiator["formatted"]
                )
        # slapping someone else
        else:
            first_message = "{} slaps {} around a bit with a large trout 🐟💥".format(
                initiator["formatted"], target["formatted"]
            )

            if diceroll > 89:
                second_message = "{} with the home run!, {} is outta there!".format(
                    initiator["formatted"], target["formatted"]
                )

            elif diceroll > 10:
                second_message = (
                    "{} with the animal cruelty, and {} with the broken nose!!".format(
                        initiator["formatted"], target["formatted"]
                    )
                )

            else:
                second_message = (
                    "{}, excuse me, this is a ✝️Christian Server✝️! No Violence!".format(
                        initiator["formatted"]
                    )
                )

        await ctx.send(first_message)
        time.sleep(1)
        await ctx.send(second_message)


async def setup(bot):
    await bot.add_cog(Miscellaneous(bot))
