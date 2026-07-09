-- Example queries for building the weekly Wrapped, assuming "this week" = last 7 days.
-- Swap the guild_id placeholder and adjust the interval as needed.

-- Most active member of the week (by message count)
select user_id, count(*) as message_count
from wrapped_messages
where guild_id = '<GUILD_ID>'
  and created_at >= now() - interval '7 days'
group by user_id
order by message_count desc
limit 1;

-- Most active time of day (hour of day with the most messages, server timezone-adjusted)
select extract(hour from created_at at time zone 'Australia/Adelaide') as hour_of_day,
       count(*) as message_count
from wrapped_messages
where guild_id = '<GUILD_ID>'
  and created_at >= now() - interval '7 days'
group by hour_of_day
order by message_count desc
limit 1;

-- Busiest day of the week so far
select date_trunc('day', created_at at time zone 'Australia/Adelaide') as day,
       count(*) as message_count
from wrapped_messages
where guild_id = '<GUILD_ID>'
  and created_at >= now() - interval '7 days'
group by day
order by message_count desc
limit 1;

-- Total messages sent during the week
select count(*) as total_messages
from wrapped_messages
where guild_id = '<GUILD_ID>'
  and created_at >= now() - interval '7 days';

-- Most-used emoji of the week (reactions)
select emoji, count(*) as uses
from wrapped_reactions
where guild_id = '<GUILD_ID>'
  and created_at >= now() - interval '7 days'
group by emoji
order by uses desc
limit 1;

-- Most-reacted-to message of the week
select message_id, count(*) as reaction_count
from wrapped_reactions
where guild_id = '<GUILD_ID>'
  and created_at >= now() - interval '7 days'
group by message_id
order by reaction_count desc
limit 1;
