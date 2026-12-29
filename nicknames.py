import asyncio
from contextlib import closing
from typing import Literal, Optional

import discord
from discord import app_commands

import config
import database
import generator
import preferences

TARGET = config.WEAPART_ID
_locks = {}


def lock(guild_id):
    return _locks.setdefault(guild_id, asyncio.Lock())


def initialize():
    with closing(database.connect()) as db, db:
        db.executescript("""
            CREATE TABLE IF NOT EXISTS nickname_blocks (
                guild_id INTEGER NOT NULL,
                target_id INTEGER NOT NULL,
                caller_id INTEGER NOT NULL,
                PRIMARY KEY (guild_id, target_id, caller_id)
            );
            CREATE TABLE IF NOT EXISTS nickname_original (
                guild_id INTEGER NOT NULL,
                target_id INTEGER NOT NULL,
                nick TEXT,
                last_generated TEXT,
                PRIMARY KEY (guild_id, target_id)
            );
        """)
        columns = {r[1] for r in db.execute("PRAGMA table_info(nickname_original)")}
        if "last_generated" not in columns:
            db.execute("ALTER TABLE nickname_original ADD COLUMN last_generated TEXT")


def saved_name(guild_id):
    with closing(database.connect()) as db:
        return db.execute("""
            SELECT nick, last_generated FROM nickname_original
            WHERE guild_id=? AND target_id=?
        """, (guild_id, TARGET)).fetchone()


def forget(guild_id):
    with closing(database.connect()) as db, db:
        db.execute("DELETE FROM nickname_original WHERE guild_id=? AND target_id=?",
                   (guild_id, TARGET))


def record(guild_id, original, generated):
    with closing(database.connect()) as db, db:
        db.execute("""
            INSERT INTO nickname_original(guild_id, target_id, nick, last_generated)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(guild_id, target_id) DO UPDATE SET
                nick=excluded.nick, last_generated=excluded.last_generated
        """, (guild_id, TARGET, original, generated))


def blocks(guild_id):
    with closing(database.connect()) as db:
        return {row[0] for row in db.execute(
            "SELECT caller_id FROM nickname_blocks WHERE guild_id=? AND target_id=?",
            (guild_id, TARGET),
        )}


def set_allowed(guild_id, caller_id, allowed):
    # Caller 0 is the server-wide switch. Individual blocks persist independently.
    with closing(database.connect()) as db, db:
        if allowed:
            db.execute("DELETE FROM nickname_blocks WHERE guild_id=? AND target_id=? AND caller_id=?",
                       (guild_id, TARGET, caller_id))
        else:
            db.execute("INSERT OR IGNORE INTO nickname_blocks VALUES (?, ?, ?)",
                       (guild_id, TARGET, caller_id))


def status(guild_id, caller_id):
    denied = blocks(guild_id)
    server = "off" if 0 in denied else "on"
    if caller_id:
        rule = "blocked" if caller_id in denied else "allowed"
        return f"Server: {server}\nSelected user: {rule}"
    return f"Server: {server}\nIndividually blocked: {len(denied - {0})}"


async def change(interaction, mask, last):
    guild = interaction.guild
    caller = interaction.user.id
    if not TARGET or guild is None:
        return "Nickname changes aren't configured here."
    async with lock(guild.id):
        denied = blocks(guild.id)
        if 0 in denied or caller in denied:
            return "Nickname change unavailable."
        target_mask = preferences.get_mask(TARGET)
        try:
            if mask == target_mask:
                nick = last
            else:
                selection = preferences.selection(target_mask)
                nick = "".join(generator.generate_parts(selection))
        except ValueError:
            return "No usable nickname pool."
        if not 1 <= len(nick) <= 32:
            return "Nickname outside Discord's length limit."
        try:
            member = await guild.fetch_member(TARGET)
            current = member.nick
            saved = saved_name(guild.id)
            original = current
            if saved is not None:
                previous, generated = saved
                if generated is None or current == generated:
                    original = previous
                else:
                    forget(guild.id)
            if current == nick:
                return "Nickname unchanged."
            edited = await member.edit(nick=nick, reason=f"Weapart requested by {caller}")
            applied = edited.nick if edited is not None else nick
            if applied and applied != current:
                record(guild.id, original, applied)
            elif applied == current:
                return "Nickname unchanged."
            else:
                forget(guild.id)
        except discord.Forbidden:
            return "Check Manage Nicknames and the bot's role position."
        except discord.NotFound:
            return "Weeples isn't in this server."
        except discord.HTTPException:
            return "Discord couldn't apply the nickname."
        return "Nickname changed."


async def restore(guild, legacy=False):
    async with lock(guild.id):
        saved = saved_name(guild.id)
        if saved is None:
            return "No saved nickname for this server."
        original, generated = saved
        try:
            member = await guild.fetch_member(TARGET)
            if member.nick == original:
                forget(guild.id)
                return "Original nickname already in place."
            if generated is None:
                if not legacy:
                    return "This save predates tracking. Use /restore legacy:True to apply the old nickname."
            elif member.nick != generated:
                forget(guild.id)
                return "Kept the newer nickname."
            await member.edit(nick=original, reason="Weapart nickname restored")
        except discord.HTTPException:
            return "Couldn't restore the nickname. The original is still saved."
        forget(guild.id)
        return "Original nickname restored."


def register(tree, guild):
    @tree.command(name="consent", description="Manage who can rename you here.", guild=guild)
    @app_commands.describe(user="Leave blank to change the server-wide rule.")
    async def consent(interaction: discord.Interaction,
                      action: Literal["status", "revoke", "allow"] = "status",
                      user: Optional[discord.User] = None):
        if interaction.user.id != TARGET:
            await interaction.response.send_message("Only Weeples can change this.", ephemeral=True)
            return
        await interaction.response.defer(ephemeral=True, thinking=True)
        caller = user.id if user else 0
        async with lock(interaction.guild_id):
            if action != "status":
                set_allowed(interaction.guild_id, caller, action == "allow")
            message = status(interaction.guild_id, caller)
        await interaction.edit_original_response(content=message, allowed_mentions=discord.AllowedMentions.none())

    @tree.command(name="restore", description="Restore your original server nickname.", guild=guild)
    @app_commands.describe(legacy="Use an older save that has no recorded bot nickname.")
    async def restore_command(interaction: discord.Interaction, legacy: bool = False):
        if interaction.user.id != TARGET:
            await interaction.response.send_message("Only Weeples can restore this nickname.", ephemeral=True)
            return
        await interaction.response.defer(ephemeral=True, thinking=True)
        await interaction.edit_original_response(content=await restore(interaction.guild, legacy))
