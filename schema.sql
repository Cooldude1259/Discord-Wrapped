-- Run this in the Supabase SQL editor before starting the bot.
-- No message content is ever stored — only who/when/where.

create table if not exists wrapped_messages (
    id bigint generated always as identity primary key,
    user_id text not null,
    channel_id text not null,
    guild_id text not null,
    created_at timestamptz not null default now()
);

create table if not exists wrapped_reactions (
    id bigint generated always as identity primary key,
    user_id text not null,        -- who reacted
    channel_id text not null,
    guild_id text not null,
    message_id text not null,
    emoji text not null,          -- unicode emoji or custom emoji name
    created_at timestamptz not null default now()
);

-- Helpful indexes for the weekly Wrapped queries (busiest day, top member, etc.)
create index if not exists idx_wrapped_messages_guild_time on wrapped_messages (guild_id, created_at);
create index if not exists idx_wrapped_messages_user on wrapped_messages (guild_id, user_id);

create index if not exists idx_wrapped_reactions_guild_time on wrapped_reactions (guild_id, created_at);
create index if not exists idx_wrapped_reactions_emoji on wrapped_reactions (guild_id, emoji);

-- Row Level Security: lock these down since only the bot (service_role key) should write.
alter table wrapped_messages enable row level security;
alter table wrapped_reactions enable row level security;

-- No public policies are created here on purpose — the bot should use the
-- service_role key (server-side only), which bypasses RLS. Your GitHub Pages
-- Wrapped presentation should read through a scoped API/edge function rather
-- than querying these tables directly with a public key.
