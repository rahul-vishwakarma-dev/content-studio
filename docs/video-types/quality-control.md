# Quality control

Checks for every format. Each format page adds its own list in section 18.

## 1. Verify the real file
    ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=codec_name,width,height,pix_fmt,r_frame_rate,nb_read_frames,duration -of default=nw=1 video.mp4
    ffprobe -v error -select_streams a -show_entries stream=codec_name,sample_rate,channels -of default=nw=1 video.mp4

| Field | All four types |
|---|---|
| Size | 1080×1920 |
| Frame rate | 30/1 |
| Codec, pixels | h264, yuv420p |
| Audio | Types 1, 2, 3: AAC. Type 4 samples: none yet |

Report the measured values, not the file name or the settings. Never enlarge a smaller render and call it 1080p. Rendering must be native.

## 2. Look at the video
    ffmpeg -v error -y -i video.mp4 -vf "fps=2,scale=270:-1,tile=5x4" -frames:v 1 contact_sheet.jpg
    ffmpeg -v error -y -ss 3.4 -i video.mp4 -frames:v 1 frame.png

- Inspect the exported video, not only the viewport or the source stills.
- Check the first frame, the last frame and both sides of every cut.
- `tile=5x4` at 2 fps covers 10 s; lower the fps for longer videos.
- If you judged motion from stills only, say so.

## 3. Loudness (Types 1 and 2: −14 LUFS)
    ffmpeg -hide_banner -i video.mp4 -af loudnorm=print_format=summary -f null -

## 4. Content
- [ ] Facts sourced; names, costume and props correct
- [ ] Hook clear in the first 2 seconds
- [ ] Captions correct, readable on a phone, not on faces
- [ ] Characters consistent between shots
- [ ] Style belongs to one Video Type only
- [ ] No third-party footage, music or logos
- [ ] Katha Kosh sound: the build log says `SOUND … OK` (voice 22 dB or more above the music)
- [ ] Complete ending

## 5. Before publishing
- [ ] Rahul's approval where the format requires it
- [ ] Slot free, daily limit respected, not a duplicate
- [ ] Title, description and thumbnail checked

## Reporting
State what was checked and what was not. Do not write "verified", "pushed" or "published" unless you confirmed it.
