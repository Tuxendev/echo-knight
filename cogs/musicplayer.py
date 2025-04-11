# echo knight's music player
import asyncio
import logging
import os
from typing import cast

import discord
import wavelink
from discord.ext import commands


class MusicPlayer(commands.Cog):
    """ Music player class for echo knight """
    def __init__(self, bot):
        self.bot = bot
        self.lavalink = os.getenv("LAVALINK_URI")

    async def cog_load(self) -> None:
        nodes = [wavelink.Node(uri=self.lavalink, password="youshallnotpass")]
        await wavelink.Pool.connect(nodes=nodes, client=self.bot, cache_capacity=100)

    @commands.Cog.listener()
    async def on_wavelink_node_ready(
        self, payload: wavelink.NodeReadyEventPayload
    ) -> None:
        """Handle the event when the Wavelink node is ready."""
        logging.info(
            "Wavelink Node connected: %r | Resumed: %s", payload.node, payload.resumed
        )

    @commands.Cog.listener()
    async def on_wavelink_track_start(
        self, payload: wavelink.TrackStartEventPayload
    ) -> None:
        """Handles when a track starts playing."""
        player: wavelink.Player = payload.player
        if not player:
            return

        track: wavelink.Track = payload.track
        embed = discord.Embed(
            title="🎶 Now Playing",
            description=f"**{track.title}** by `{track.author}`",
            color=discord.Color.blurple(),
        )

        # Check if artwork is available and set the image
        if track.artwork:
            embed.set_image(url=track.artwork)
        else:
            embed.set_thumbnail(
                url="https://static-00.iconduck.com/assets.00/tools-rip-audio-cd-icon-1024x1024-zho3i5cr.png"
            )  # Default image if no artwork is found

        # Convert track length to minutes:seconds format
        length_seconds = track.length // 1000  # Convert from milliseconds to seconds
        minutes, seconds = divmod(length_seconds, 60)
        embed.add_field(
            name="Duration", value=f"{minutes:02}:{seconds:02}", inline=True
        )

        # Add album information if available
        if track.album.name:
            embed.add_field(name="Album", value=track.album.name, inline=True)

        # Add source (YouTube, Spotify) information if available
        if track.source:
            embed.add_field(name="Source", value=track.source, inline=True)
        logging.info(f'Playing {track.title}')
        await player.home.send(embed=embed)

    @commands.Cog.listener()
    async def on_wavelink_track_end(
        self, payload: wavelink.TrackEndEventPayload
    ) -> None:
        """Automatically disconnects when the queue naturally ends."""
        player: wavelink.Player = payload.player

        if hasattr(player, "manually_stopped") and player.manually_stopped:
            player.manually_stopped = False
            return

        if not player.queue and not player.playing:  # If queue is empty, disconnect

            await player.disconnect()
            await player.home.send("🎵 No more songs in the queue. I'm disconnecting.")

    @commands.command()
    async def play(self, ctx: commands.Context, *, query) -> None:
        """Play a song with the given query."""
        if not ctx.guild:
            return

        player: wavelink.Player
        player = cast(wavelink.Player, ctx.voice_client)  # type: ignore

        if not player:
            try:
                player = await ctx.author.voice.channel.connect(cls=wavelink.Player)  # type: ignore
            except AttributeError:
                await ctx.send(
                    "Please join a voice channel first before using this command."
                )
                return
            except discord.ClientException:
                await ctx.send(
                    "I was unable to join this voice channel. Please try again."
                )
                return

        player.autoplay = wavelink.AutoPlayMode.partial

        # Lock the player to this channel...
        if not hasattr(player, "home"):
            player.home = ctx.channel
        elif player.home != ctx.channel:
            await ctx.send(
                f"You can only play songs in {player.home.mention}, as the player has already started there."
            )
            return

        tracks: wavelink.Search = await wavelink.Playable.search(query)
        if not tracks:
            await ctx.send(
                f"{ctx.author.mention} - Could not find any tracks with that query. Please try again."
            )
            return

        if isinstance(tracks, wavelink.Playlist):
            # tracks is a playlist...
            added: int = await player.queue.put_wait(tracks)
            await ctx.send(
                f"Added the playlist **`{tracks.name}`** ({added} songs) to the queue."
            )
        else:
            track: wavelink.Playable = tracks[0]
            await player.queue.put_wait(track)
            await ctx.send(f"Added **`{track}`** to the queue.")

        if not player.playing:
            await player.play(player.queue.get(), volume=30)

        # Optionally delete the invokers message...
        try:
            await ctx.message.delete()
        except discord.HTTPException:
            pass

    @commands.command()
    async def queue(self, ctx: commands.Context) -> None:
        """Show the current song queue."""
        player: wavelink.Player = cast(wavelink.Player, ctx.voice_client)

        if not player or not player.queue:
            await ctx.send("The queue is empty.")
            return

        # Convert queue to a list (ensure we have tracks)
        upcoming_tracks = list(player.queue)

        if not upcoming_tracks:
            await ctx.send("The queue is empty.")
            return

        # Format the queue output correctly
        queue_list = "\n".join(
            [
                f"{i + 1}. **{track.title}** ({track.length // 60000}:{(track.length // 1000) % 60:02d})"
                for i, track in enumerate(upcoming_tracks[:10])
            ]
        )

        embed = discord.Embed(
            title="Music Queue", description=queue_list, color=discord.Color.blue()
        )
        await ctx.send(embed=embed)

    @commands.command()
    async def pause(self, ctx: commands.Context) -> None:
        """Pause the currently playing song."""
        player: wavelink.Player = cast(wavelink.Player, ctx.voice_client)

        if not player or not player.playing:
            await ctx.send("I'm not playing anything right now.")
            return

        await player.pause(True)
        await ctx.send("⏸️ Paused the music.")

    @commands.command()
    async def resume(self, ctx: commands.Context) -> None:
        """Resume the paused song."""
        player: wavelink.Player = cast(wavelink.Player, ctx.voice_client)

        if not player or not player.paused:
            await ctx.send("There's nothing paused to resume.")
            return

        await player.pause(False)
        await ctx.send("▶️ Resumed the music.")

    @commands.command()
    async def skip(self, ctx: commands.Context) -> None:
        """Skip the current song and play the next in the queue."""
        player: wavelink.Player = cast(wavelink.Player, ctx.voice_client)

        if not player or not player.playing:
            await ctx.send("There's nothing playing to skip.")
            return

        if not player.queue:
            await ctx.send("There are no more songs in the queue to skip to.")
            return

        # Skip the current track
        await player.stop()

        # Inform the user
        await ctx.send("⏭️ Skipped the current song. Playing the next one.")

    @commands.command()
    async def stop(self, ctx: commands.Context) -> None:
        """Stops playback, clears the queue, and disconnects."""
        player: wavelink.Player = ctx.voice_client
        if not player or not player.playing:
            await ctx.send("I'm not playing anything right now.")
            return

        # set manual stop flag
        player.manually_stopped = True

        # Stop playback and clear the queue
        await player.stop()
        player.queue.clear()

        # Pauses for 1 second to clear buffer this prevents blip
        await asyncio.sleep(1)
        await player.disconnect()
        await ctx.send("⏹️ Playback stopped. Disconnecting.")

    @commands.command()
    async def nowplaying(self, ctx: commands.Context) -> None:
        """Show the currently playing track with current position, remaining time, source, and artwork."""
        player = ctx.voice_client
        if not player or not player.current:
            await ctx.send("No track is currently playing.")
            return

        track = player.current

        # Get the current position from PlayerBasicState
        current_position = (
            player.position // 1000
        )  # Convert from milliseconds to seconds
        length_seconds = track.length // 1000  # Convert from milliseconds to seconds
        remaining_time = length_seconds - current_position  # Remaining time in seconds

        # Debugging log to check position and length in milliseconds
        print(
            f"Track Position (ms): {player.position}, Track Length (ms): {track.length}"
        )

        # Log the current position and remaining time for debugging
        print(
            f"Current Position (s): {current_position}, Remaining Time (s): {remaining_time}"
        )

        # Convert to minutes:seconds format
        def format_time(seconds):
            minutes, seconds = divmod(seconds, 60)
            return f"{minutes:02}:{seconds:02}"

        current_time = format_time(current_position)
        remaining_time_str = format_time(remaining_time)

        # Embed to display the current position, remaining time, source, and artwork
        embed = discord.Embed(
            title="🎶 Now Playing",
            description=f"**{track.title}** by `{track.author}`",
            color=discord.Color.blurple(),
        )

        # Add current position and remaining time
        embed.add_field(name="Current Position", value=current_time, inline=True)
        embed.add_field(name="Remaining Time", value=remaining_time_str, inline=True)

        # Add source (e.g., YouTube, Spotify) if available
        if track.source:
            embed.add_field(name="Source", value=track.source, inline=True)

        # Set artwork as thumbnail (if available)
        if track.artwork:
            embed.set_image(url=track.artwork)
        else:
            embed.set_thumbnail(
                url="https://static-00.iconduck.com/assets.00/tools-rip-audio-cd-icon-1024x1024-zho3i5cr.png"
            )  # Default image if no artwork is found

        await ctx.send(embed=embed)

    @commands.command()
    async def volume(self , ctx: commands.Context , volume: int):
        """controls volume of player using int 0-1000"""
        player: wavelink.Player = cast(wavelink.Player , ctx.voice_client)
        # accepts 0-1000 as an option
        await player.set_volume(volume)
        logging.info(f'player volume set to {player.volume} by {ctx.author}')
        await ctx.send(f'Volume set to {player.volume}')



async def setup(bot):
    await bot.add_cog(MusicPlayer(bot))
