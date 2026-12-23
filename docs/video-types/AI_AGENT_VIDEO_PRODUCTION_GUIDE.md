# AI agent video production guide

For any AI agent that makes a video for Katha Kosh, Kabhi Socha? or Big Head Tales. No chat history is needed.

## Input you should have
| Field | Example |
|---|---|
| Channel | Katha Kosh |
| Video Type | 4 |
| Topic | Why Shani Dev walks with a limp |
| Target duration | 30 s |
| Language | Hindi |
| Aspect ratio | 9:16 |
| Narration and audio | Hindi voice, soft music |
| Required output | MP4 for review, contact sheet |

If a field is missing, use the default on the format page and say so. If the brief does not name the Video Type: Katha Kosh is Type 4, Kabhi Socha? is Type 5, Big Head Tales is Type 3. A cartoon short with the cartoon kit is Type 6 (English, no channel yet). Types 1 and 2 are retired.

## Procedure
1. **Identify the channel.**
2. **Select the Video Type.**

   | Channel | Type | Page | Notion page |
   |---|---|---|---|
   | Katha Kosh, old look (retired) | 1 | [katha-kosh-original.md](katha-kosh-original.md) | [01](https://app.notion.com/p/43e75ba8649e81a68408f3224de2b2f5) |
   | Kabhi Socha?, photo look (retired) | 2 | [kabhi-socha.md](kabhi-socha.md) | [02](https://app.notion.com/p/43e75ba8649e81ac98cad1ec08e8b59c) |
   | **Big Head Tales** | 3 | [big-head-tales-3d.md](big-head-tales-3d.md) | [03](https://app.notion.com/p/43e75ba8649e81dca764ca5222c2eb53) |
   | **Katha Kosh** | 4 | [katha-kosh-illustrated-2d.md](katha-kosh-illustrated-2d.md) | [04](https://app.notion.com/p/43e75ba8649e8134987bf96ab7a05f6e) |
   | **Kabhi Socha?** | 5 | [kabhi-socha-3d-cutaway.md](kabhi-socha-3d-cutaway.md) | [05](https://app.notion.com/p/43f75ba8649e8143950ad602544d275f) |
   | None yet (English comedy) | 6 | [cartoon-kit.md](cartoon-kit.md) | [06](https://app.notion.com/p/43f75ba8649e81c08d58d1f215faff36) |

3. **Read that format's Notion page** completely.
4. **Read its GitHub docs** and the code paths in section 23. If code and page disagree, trust the code and fix the page.
5. **Never mix visual identities.** One video uses one engine, one character style and one lettering style.
6. **Reuse approved assets** before making new ones.
7. **Respect the labels.** Keep what is APPROVED. Use EXPERIMENTAL only in tests. Do not use NOT APPROVED or DEPRECATED. Ask or test when something is UNKNOWN.
8. **Render to the correct specification:** native 1080×1920, 30 fps, H.264, yuv420p.
9. **Make a contact sheet** and look at it.
10. **Inspect the final export**, including the first and last frame and every cut.
11. **Verify with FFprobe** and report the measured values.
12. **Record what you learned**, including failures.
13. **Update the docs**, here and in Notion, when a rule changes.
14. **Never overwrite another channel's rules.** A lesson for one format stays on that format's page.

Commands and accident risks: [production-workflow.md](production-workflow.md). Checks: [quality-control.md](quality-control.md).

## You may not, without Rahul's approval
- Publish a video or trigger a public release outside the existing automatic schedule
- Spend paid credits or money
- Delete scheduled content, or cancel a slot without recording why
- Change published videos or another channel's content
- Mark a look or video as approved

Never put API keys in chat, code or docs.

## Prompt to start any video
    Read docs/video-types/AI_AGENT_VIDEO_PRODUCTION_GUIDE.md and the page for Video Type [3, 4, 5 or 6].
    Channel: [ ]  Topic: [ ]  Duration: [ ]  Language: [ ]  Aspect ratio: 9:16
    Narration/audio: [ ]  Output: [ ]
    Return first: sources, script, shot table, reused assets, missing assets, UNKNOWN items that affect this video.
    Then stills, then the full render without posting, a contact sheet and FFprobe values.

## Final report
Say what was made, where the file is, the FFprobe values, what you checked by eye, what you did not check, and what needs Rahul's decision.
