# Wrapped Activity Logger

A tiny discord.py bot that just sits in your server logging *who* sent a
message and *who* reacted with *what* emoji, with timestamps — no message
content is ever stored. Built to feed the weekly Discord Wrapped.

## What it logs

| Table               | Captures                                              |
|----------------------|-------------------------------------------------------|
| `wrapped_messages`   | user_id, channel_id, guild_id, created_at             |
| `wrapped_reactions`  | user_id (reactor), channel_id, guild_id, message_id, emoji, created_at |

## Setup

1. **Create the Discord bot**
   - Go to the [Discord Developer Portal](https://discord.com/developers/applications) → New Application.
   - Bot tab → Reset Token → copy it into `DISCORD_TOKEN`.
   - Under Privileged Gateway Intents, enable **Server Members Intent** if you
     later want usernames rather than raw IDs. Message Content Intent is
     *not* needed — this bot never reads message text.
   - OAuth2 → URL Generator → scopes: `bot`. Permissions: `Read Messages/View Channels`,
     `Read Message History` (needed to see reactions added to messages).
   - Invite it to your server with the generated URL.

2. **Create the Supabase tables**
   - Run `schema.sql` in your Supabase project's SQL editor.
   - Grab your project URL and **service_role** key (Project Settings → API)
     — use the service_role key here since this runs server-side only and
     needs to bypass RLS. Never expose this key client-side.

3. **Configure environment variables**
   - Copy `.env.example` to `.env` and fill in the three values.

4. **Run it locally to test**
   ```
   pip install -r requirements.txt
   python bot.py
   ```
   In Discord, run `!wrapped-ping` to confirm it's alive and logging.

## Hosting (since there's no Pi for this one)

This needs to run 24/7, so it needs a host that keeps a process alive
continuously — not something like GitHub Actions or Vercel functions, which
aren't built for long-running connections. A few options that fit your
existing "hosted, not self-hosted" preference:

- **Railway** — easiest option. Push this folder to a GitHub repo, connect
  it in Railway, set the three env vars in its dashboard, done. Free trial
  credit, then a small monthly cost once that runs out.
- **Fly.io** — has a persistent free allowance suitable for a small bot like
  this (single shared-cpu VM). A bit more setup (a `fly.toml` + Dockerfile)
  than Railway.
- **Render (Background Worker)** — reliable, but background workers aren't
  on Render's free tier the way web services are.

Once you pick one, say which and I'll write the matching deploy config
(Dockerfile / Procfile / fly.toml) for it.

## Next step

Once this has been logging for a few days, the `wrapped_queries.sql` file
has ready-to-run queries for each of your Wrapped stats (most active member,
busiest day, most active hour, total messages, top emoji, most-reacted
message) that your GitHub Pages presentation layer can pull from.
