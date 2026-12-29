import generator
import discord
import os
from discord import app_commands

# Configuration
TOKEN = os.environ["DISCORD_TOKEN"]
GUILD = discord.Object(id=int(os.environ["DISCORD_GUILD_ID"]))

# Peripheral initialization
intents = discord.Intents.default()
client = discord.Client(intents=intents)
tree = app_commands.CommandTree(client)


# Event callbacks
@client.event
async def on_ready():
    print("Weapart initialized successfully.")
    print(f"Connected as {client.user}")
    print(f"Client ID: {client.user.id}")


@tree.command(name="ping", description="Check Weapart's connection.", guild=GUILD)
async def ping(interaction: discord.Interaction):
    latency = round(client.latency * 1000)
    await interaction.response.send_message(f"Pong! {latency} ms")


# Command Sync
@client.event
async def setup_hook():
    synced = await tree.sync(guild=GUILD)
    print(f"[SYNC] {len(synced)} commands registered")

@tree.command(
    name="weapart",
    description="Generate random Weaparts.",
    guild=GUILD
)
@app_commands.describe(
    amount="Number of Weaparts to generate (1-50)."
)
async def weapart(
    interaction: discord.Interaction,
    amount: app_commands.Range[int, 1, 50] = 1
):
    names = generator.generate_multiple(amount)
    embed = discord.Embed(
        title="Weapart Generator",
        description="\n".join(names),
        color=0x023E8A
    )

    await interaction.response.send_message(embed=embed)

# Should be always at the end...
client.run(TOKEN)
