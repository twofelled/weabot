import generator
import discord
import os
from discord import app_commands

# Configuration
TOKEN = os.environ["DISCORD_TOKEN"]
GUILD = discord.Object(id=1587345289277079668)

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


# Main execution


@tree.command(
    name="weapart",
    description="Generate a random Weapart.",
    guild=GUILD
)
async def weapart(interaction: discord.Interaction):
    name = generator.generate()

    embed = discord.Embed(
        title="Weapart Generator",
        description=name,
        color=0x023E8A
    )

    await interaction.response.send_message(embed=embed)


client.run(TOKEN)
