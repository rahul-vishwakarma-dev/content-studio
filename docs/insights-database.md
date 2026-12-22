# Insights database (Supabase project `content-studio`)

Every channel's numbers, one row per day. Claude reads it through the Supabase connector (project id `bthsvratilesxxuffffo`).

| Read this | For |
|---|---|
| `post_scorecard` | newest numbers of every post: views, like rate, share+save rate, watch %, skip rate |
| `post_growth` | how many views each post gained per day |
| `account_growth` | followers and channel views per day, with the daily change |
| `account_daily.raw` | Instagram/YouTube account analytics as received (daily reach, breakdowns) |
| `yt_studio_daily`, `yt_studio_video`, `yt_studio_breakdown` | YouTube Studio numbers (engaged views, retention %, subscribers per video, traffic source, country, device, age/gender), read from Google by `tools/yt_studio.py`. The Katha Kosh rows with `as_of` 22 Dec 2026 were copied from vidIQ |
| `yt_retention` | Second-by-second retention curve of each video (100 points) |

`channel` is `katha-kosh`, `kabhi-socha` or `big-head-tales`. A `null` means "not available", never zero.

```sql
select title, views, avg_view_pct, like_rate from post_scorecard
where channel = 'big-head-tales' order by views desc;
```

## Where the numbers come from

The workflow **Insights · all channels** runs after midnight IST, and once more between about 2:05 and 5:30 PM IST for YouTube watch time.

| Channel | Source | Watch time |
|---|---|---|
| Katha Kosh Instagram | Upload-Post (Zernio until 22 Dec 2026); the newest 50 reels are read each time | yes (average watch, skip rate) |
| Katha Kosh YouTube | Zernio + Upload-Post | partly, from the afternoon run |
| Big Head Tales YouTube | Upload-Post (`tools/yt_stats.py`) | partly, from the afternoon run |
| Kabhi Socha YouTube | public YouTube counts + Buffer | no: the channel is not signed in to an analytics service |

- Watch time is not guaranteed: on 22 Dec 2026 Upload-Post's quota ran out after about 30 videos.
- Upload-Post's YouTube Analytics quota opens around 08:35 UTC and is usually gone by 14:00 UTC. GitHub starts scheduled runs hours late, so the workflow tries many times and only the first run inside 08:35-12:00 UTC does the work. YouTube itself publishes watch time 2-3 days late, so new videos have none at first. A run without watch time never erases it (`keep_known` trigger).
- Missed days: run the workflow by hand with **backfill** ticked. It replays every snapshot in the git history; running it twice is harmless.
- New channel: add it to `channels` in the database and to `CHANNELS` in `tools/yt_stats.py`.
- Table changes are in `docs/sql/`; apply them before merging code that needs them.

## Connecting a channel to Google (once per channel)

`tools/yt_studio.py` needs `BHT_YT_CLIENT_ID` + `BHT_YT_CLIENT_SECRET` (a Google "Web application" client with the redirect URI
`https://developers.google.com/oauthplayground`, used for every channel; the app must be **published**, or sign-ins end after 7 days) and one
refresh token per channel: `BHT_YT_REFRESH_TOKEN` (also used for direct uploads, so it has the `youtube.upload` scope too),
`KK_YT_STATS_REFRESH_TOKEN`, `KS_YT_STATS_REFRESH_TOKEN`. The channel owner makes them in Google's OAuth Playground with "Use your own OAuth
credentials", scopes `yt-analytics.readonly` and `youtube.readonly`. All of them live in GitHub Secrets only.
A channel without its secret is skipped; a token of the wrong channel is refused.
