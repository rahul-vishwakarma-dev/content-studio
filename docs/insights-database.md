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

`channel` is `katha-kosh`, `kabhi-socha`, `big-head-tales` or `oops-ahoy`. A `null` means "not available", never zero.

```sql
select title, views, avg_view_pct, like_rate from post_scorecard
where channel = 'big-head-tales' order by views desc;
```

## Where the numbers come from

The workflow **Insights · all channels** runs once a day, after midnight IST (GitHub may start it hours late). Run it by hand for numbers right now.

| Channel | Source | Watch time |
|---|---|---|
| Katha Kosh Instagram | Upload-Post (Zernio until 22 Dec 2026); the newest 50 reels are read each time | yes (average watch, skip rate) |
| YouTube, all three channels | views, likes: Upload-Post (`tools/yt_stats.py`), Zernio, Buffer. Watch time, retention, traffic, audience: Google (`tools/yt_studio.py`) | yes, 2-3 days late |

- YouTube itself publishes watch time 2-3 days late, so new videos have none at first. Over 100% watched means replays. A run without a number never erases a known one (`keep_known` trigger).
- Deep scan: run the workflow by hand with **deep** ticked. `tools/yt_deep.py` writes each video's views per day, traffic source, country and subscribed share to `state/yt_deep.json`.
- Missed days: run the workflow by hand with **backfill** ticked. It replays every snapshot in the git history; running it twice is harmless.
- New channel: add it to `channels` in the database and to `CHANNELS` in `tools/yt_stats.py` and `tools/yt_studio.py`.
- Table changes are in `docs/sql/`; apply them before merging code that needs them.

## Connecting a channel to Google (once per channel)

`tools/yt_studio.py` needs `BHT_YT_CLIENT_ID` + `BHT_YT_CLIENT_SECRET` (a Google "Web application" client with the redirect URI
`https://developers.google.com/oauthplayground`, used for every channel; the app must be **published**, or sign-ins end after 7 days) and one
refresh token per channel: `BHT_YT_REFRESH_TOKEN` (also used for direct uploads, so it has the `youtube.upload` scope too),
`KK_YT_STATS_REFRESH_TOKEN`, `KS_YT_STATS_REFRESH_TOKEN`. The channel owner makes them in Google's OAuth Playground with "Use your own OAuth
credentials", scopes `yt-analytics.readonly` and `youtube.readonly`. All of them live in GitHub Secrets only.
A channel without its secret is skipped; a token of the wrong channel is refused.

All three channels were connected and checked on 22 Dec 2026. Each sign-in also has the upload permission.

To see what each sign-in may do, run the workflow **YouTube · check sign-ins (all channels)**. It only reads.
