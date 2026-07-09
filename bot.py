"""
Wrapped Activity Logger
------------------------
A minimal discord.py bot that passively logs *who* is active and *when*,
without storing message content. Two things get logged:

1. Messages  -> who sent one, in which channel, at what timestamp.
2. Reactions -> who reacted, with which emoji, on whose message, at what timestamp.

Data is written to Supabase (Postgres) via the REST API using httpx,
so this has no local database and no self-hosted storage to manage.

Environment variables required:
  DISCORD_TOKEN     - your bot's token
  SUPABASE_URL      - e.g. https://xxxx.supabase.co
  SUPABASE_KEY      - a service_role or anon key with insert access to the tables below

Run:
  pip install -r requirements.txt
  python bot.py
"""

import os
import logging
from datetime import datetime, timezone

import discord
from discord.ext import commands
import httpx

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
log = logging.getLogger("wrapped-bot")

DISCORD_TOKEN = os.environ["DISCORD_TOKEN"]
SUPABASE_URL = os.environ["SUPABASE_URL"].rstrip("/")
SUPABASE_KEY = os.environ["SUPABASE_KEY"]

SUPABASE_HEADERS = {
    "apikey": SUPABASE_KEY,
    "Authorization": f"Bearer {SUPABASE_KEY}",
    "Content-Type": "application/json",
    "Prefer": "return=minimal",
}

intents = discord.Intents.default()
intents.message_content = False  # we don't need content, only metadata
intents.messages = True
intents.reactions = True
intents.guilds = True

bot = commands.Bot(command_prefix="!wrapped-", intents=intents)

# A single shared async client, reused across all requests for efficiency.
http_client: httpx.AsyncClient | None = None


async def supabase_insert(table: str, row: dict) -> None:
    """Fire-and-log insert into a Supabase table. Never raises into the caller."""
    assert http_client is not None
    url = f"{SUPABASE_URL}/rest/v1/{table}"
    try:
        resp = await http_client.post(url, headers=SUPABASE_HEADERS, json=row, timeout=10)
        if resp.status_code >= 300:
            log.warning("Supabase insert into %s failed (%s): %s", table, resp.status_code, resp.text)
    except httpx.HTTPError as e:
        log.warning("Supabase insert into %s errored: %s", table, e)


@bot.event
async def on_ready():
    global http_client
    if http_client is None:
        http_client = httpx.AsyncClient()
    log.info("Logged in as %s (id: %s)", bot.user, bot.user.id)


@bot.event
async def on_message(message: discord.Message):
    # Ignore bots (including ourselves) so wrapped stats reflect real members only.
    if message.author.bot:
        return
    # Ignore DMs, only log guild activity.
    if message.guild is None:
        return

    await supabase_insert(
        "wrapped_messages",
        {
            "user_id": str(message.author.id),
            "channel_id": str(message.channel.id),
            "guild_id": str(message.guild.id),
            "created_at": datetime.now(timezone.utc).isoformat(),
        },
    )

    # Required so that any bot commands (e.g. !wrapped-ping) still work.
    await bot.process_commands(message)


@bot.event
async def on_raw_reaction_add(payload: discord.RawReactionActionEvent):
    # Ignore bot reactions and DM reactions.
    if payload.member is not None and payload.member.bot:
        return
    if payload.guild_id is None:
        return

    emoji = payload.emoji.name or str(payload.emoji)

    await supabase_insert(
        "wrapped_reactions",
        {
            "user_id": str(payload.user_id),
            "channel_id": str(payload.channel_id),
            "guild_id": str(payload.guild_id),
            "message_id": str(payload.message_id),
            "emoji": emoji,
            "created_at": datetime.now(timezone.utc).isoformat(),
        },
    )


@bot.command(name="ping")
async def ping(ctx: commands.Context):
    """Quick sanity check that the bot is alive and connected."""
    await ctx.send(f"pong ({round(bot.latency * 1000)}ms) — logging is active.")


if __name__ == "__main__":
    bot.run(DISCORD_TOKEN, log_handler=None)
