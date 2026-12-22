-- Supabase project content-studio: YouTube Studio numbers read by tools/yt_studio.py.
create table if not exists public.yt_retention(channel text not null references public.channels(slug), video_id text not null, as_of date not null,
  watch_ratio jsonb not null, vs_similar jsonb, primary key(channel, video_id));
comment on table public.yt_retention is 'Retention curve: 100 points from start to end of the video. watch_ratio 0.6 = 60% watching at that point (over 1 = replays); vs_similar 0.5 = average for similar videos';
alter table public.yt_retention enable row level security;
alter table public.yt_studio_breakdown add column if not exists viewer_pct numeric;   -- age_gender rows

-- The scorecard prefers Google's own watch numbers
create or replace view public.post_scorecard with (security_invoker=true) as
select p.channel, p.platform, p.title, p.url, p.published_at, p.views, p.likes, p.shares, p.saves, p.comments, p.skip_rate,
  coalesce(s.avg_view_s, p.avg_watch_s) as avg_watch_s, p.duration_s,
  round(100.0*p.likes/nullif(p.views,0),2) as like_rate, round(100.0*(p.shares+p.saves)/nullif(p.views,0),2) as share_save_rate,
  round(coalesce(s.avg_view_s, p.avg_watch_s)/nullif(p.duration_s,0)*100,1) as watch_pct, p.platform_post_id,
  coalesce(s.watch_min, p.watch_min) as watch_min, coalesce(s.avg_view_pct, p.avg_view_pct) as avg_view_pct, p.day as as_of,
  s.engaged_views, s.subs_gained
from public.post_latest p left join lateral (select * from public.yt_studio_video v where v.video_id = p.platform_post_id and p.platform = 'youtube'
  order by v.as_of desc limit 1) s on true;
