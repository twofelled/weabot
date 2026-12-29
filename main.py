from typing import Literal

import discord
from discord import app_commands

import config
import generator
import nicknames
import preferences
import seed_weapart
import thumbnails

GUILD = discord.Object(id=config.GUILD_ID)
client = discord.Client(intents=discord.Intents.default())
tree = app_commands.CommandTree(client)


nicknames.register(tree, GUILD)


@client.event
async def setup_hook():
    synced = await tree.sync(guild=GUILD)
    print(f"Synced {len(synced)} commands.")


@client.event
async def on_ready():
    print(f"Connected as {client.user}")


@tree.command(name="ping", description="Check gateway latency.", guild=GUILD)
async def ping(interaction: discord.Interaction):
    await interaction.response.send_message(f"Pong! {client.latency * 1000:.0f} ms")


@tree.command(name="weapart", description="Roll a Weapart.", guild=GUILD)
@app_commands.describe(amount="How many names to roll (1–50)",
                       rename="Also roll a nickname for Weeples")
async def weapart(interaction: discord.Interaction, amount: app_commands.Range[int, 1, 50] = 1,
                  rename: bool = False):
    mask = preferences.get_mask(interaction.user.id)
    try:
        selected = preferences.selection(mask)
    except ValueError as error:
        await interaction.response.send_message(str(error), ephemeral=True)
        return

    rolls = [generator.generate_parts(selected) for _ in range(amount)]
    names = [pre + suf for pre, suf in rolls]
    embed = discord.Embed(
        title="Weapart Generator",
        description="\n".join(names),
        color=0x023E8A,
    )
    embed.set_thumbnail(url=thumbnails.pick(*rolls[-1]))
    if not mask & preferences.BITS["lewd"]:
        embed.set_footer(text="SFW")
    if not rename:
        await interaction.response.send_message(embed=embed)
        return

    await interaction.response.defer(thinking=True)
    result = await nicknames.change(interaction, mask, names[-1])
    await interaction.edit_original_response(embed=embed)
    await interaction.followup.send(result, ephemeral=True)


@tree.command(name="pools", description="View or change your Weapart pools.", guild=GUILD)
@app_commands.describe(toggle="Toggle one pool or reset all five.")
async def pools(
    interaction: discord.Interaction,
    toggle: Literal["classic", "community", "meme", "limbus", "lewd", "reset"] = None,
):
    try:
        user_id = interaction.user.id
        mask = preferences.get_mask(user_id) if toggle is None else preferences.toggle(user_id, toggle)
        message = "**Your Weapart pools**\n" + preferences.describe(mask)
    except ValueError as error:
        message = str(error)
    await interaction.response.send_message(message, ephemeral=True)


if __name__ == "__main__":
    seed_weapart.seed()
    nicknames.initialize()
    generator.reload_cache()
    client.run(config.TOKEN)
