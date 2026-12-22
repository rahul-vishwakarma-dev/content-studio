-- Supabase project content-studio. Apply before the matching tools/db_sync.py runs: it sends these columns.
alter table public.post_daily add column if not exists platform_post_id text, add column if not exists watch_min numeric, add column if not exists avg_view_pct numeric;
alter table public.account_daily add column if not exists total_views numeric, add column if not exists video_count integer, add column if not exists raw jsonb;
comment on column public.account_daily.views is 'Views in the last 30 days, as the platform reports them';
comment on column public.account_daily.total_views is 'Lifetime public views of the channel';
comment on column public.account_daily.raw is 'Full account analytics answer of that day (daily reach series, breakdowns, demographics)';
comment on column public.post_daily.platform_post_id is 'YouTube video id / Instagram media id';

insert into public.channels(slug,name,niche,platforms,posting_slots,started_on,notes) values
('big-head-tales','Big Head Tales','English 3D cartoon true-history Shorts','{youtube}','7 PM IST','2026-12-16','YouTube @bigheadtalestv, channel UCNGVk6ECF4cTVN47_NAYmCw')
on conflict (slug) do nothing;

-- Several runs a day write the same row. A run that could not read a metric sends null: keep the value already known.
create or replace function public.keep_known_values() returns trigger language plpgsql set search_path = '' as $$
begin
  new := jsonb_populate_record(new, (select coalesce(jsonb_object_agg(o.key, o.value), '{}'::jsonb) from jsonb_each(to_jsonb(old)) o
         where o.value <> 'null'::jsonb and (to_jsonb(new) -> o.key) = 'null'::jsonb));
  new.updated_at := now();
  return new;
end $$;
create or replace trigger keep_known before update on public.post_daily for each row execute function public.keep_known_values();
create or replace trigger keep_known before update on public.account_daily for each row execute function public.keep_known_values();

create or replace view public.post_latest with (security_invoker=true) as
select distinct on (platform, coalesce(platform_post_id, post_key)) day, channel, platform, post_key, title, url, published_at, views, reach, likes, comments,
  shares, saves, avg_watch_s, skip_rate, duration_s, updated_at, platform_post_id, watch_min, avg_view_pct
from public.post_daily order by platform, coalesce(platform_post_id, post_key), day desc, updated_at desc;

create or replace view public.post_scorecard with (security_invoker=true) as
select channel, platform, title, url, published_at, views, likes, shares, saves, comments, skip_rate, avg_watch_s, duration_s,
  round(100.0*likes/nullif(views,0),2) as like_rate, round(100.0*(shares+saves)/nullif(views,0),2) as share_save_rate,
  round(avg_watch_s/nullif(duration_s,0)*100,1) as watch_pct, platform_post_id, watch_min, avg_view_pct, day as as_of
from public.post_latest;

create or replace view public.account_growth with (security_invoker=true) as
select day, channel, platform, followers, views, reach, likes, comments, shares, saves, profile_views, watch_min, avg_view_s, updated_at,
  followers - lag(followers) over w as followers_delta, views - lag(views) over w as views_delta,
  total_views, video_count, total_views - lag(total_views) over w as total_views_delta
from public.account_daily window w as (partition by channel, platform order by day);

create or replace view public.post_growth with (security_invoker=true) as
select day, channel, platform, coalesce(platform_post_id, post_key) as post, title, views,
  views - lag(views) over (partition by platform, coalesce(platform_post_id, post_key) order by day) as views_gained
from public.post_daily;

-- YouTube Studio numbers, copied by Claude from vidIQ (only channels signed in there)
create table if not exists public.yt_studio_daily(channel text not null references public.channels(slug), day date not null, views int, engaged_views int,
  watch_min numeric, avg_view_s numeric, avg_view_pct numeric, subs_gained int, subs_lost int, likes int, comments int, shares int, updated_at timestamptz default now(), primary key(channel,day));
create table if not exists public.yt_studio_video(channel text not null references public.channels(slug), as_of date not null, video_id text not null, views int, engaged_views int,
  watch_min numeric, avg_view_s numeric, avg_view_pct numeric, subs_gained int, likes int, comments int, shares int, primary key(channel,as_of,video_id));
create table if not exists public.yt_studio_breakdown(channel text not null references public.channels(slug), as_of date not null, kind text not null, key text not null,
  views int, engaged_views int, watch_min numeric, avg_view_s numeric, avg_view_pct numeric, primary key(channel,as_of,kind,key));
alter table public.yt_studio_daily enable row level security;
alter table public.yt_studio_video enable row level security;
alter table public.yt_studio_breakdown enable row level security;

-- 0 was stored for YouTube watch time that was simply not available that day
update public.account_daily set watch_min = null, avg_view_s = null where platform = 'youtube' and watch_min = 0;
