# Insights database (Supabase project `content-studio`)

Every channel's numbers, one row per day. Claude reads it through the Supabase connector (project id `bthsvratilesxxuffffo`).

| Read this | For |
|---|---|
| `post_scorecard` | newest numbers of every post: views, like rate, share+save rate, watch %, skip rate |
| `post_growth` | how many views each post gained per day |
| `account_growth` | followers and channel views per day, with the daily change |
| `account_daily.raw` | Instagram/YouTube account analytics as received (daily reach, breakdowns) |
| `yt_studio_daily`, `yt_studio_video`, `yt_studio_breakdown` | YouTube Studio numbers (engaged views, retention %, traffic source, country), copied from vidIQ by Claude, not by the workflow |

`channel` is `katha-kosh`, `kabhi-socha` or `big-head-tales`. A `null` means "not available", never zero.

```sql
select title, views, avg_view_pct, like_rate from post_scorecard
where channel = 'big-head-tales' order by views desc;
```

## Where the numbers come from

The workflow **Insights · all channels** runs after midnight IST and again around 2 PM IST.

| Channel | Source | Watch time |
|---|---|---|
| Katha Kosh Instagram | Zernio + Upload-Post | yes (average watch, skip rate) |
| Katha Kosh YouTube | Zernio + Upload-Post | yes, from the 2 PM run |
| Big Head Tales YouTube | Upload-Post (`tools/yt_stats.py`) | yes, from the 2 PM run |
| Kabhi Socha YouTube | public YouTube counts + Buffer | no: the channel is not signed in to an analytics service |

- Upload-Post's YouTube Analytics quota refills at 08:00 UTC and is usually gone by the night run, hence the 2 PM run. A run without watch time never erases it (`keep_known` trigger).
- Missed days: run the workflow by hand with **backfill** ticked. It replays every snapshot in the git history; running it twice is harmless.
- New channel: add it to `channels` in the database and to `CHANNELS` in `tools/yt_stats.py`.
- Table changes are in `docs/sql/`; apply them before merging code that needs them.
