# Google Colab GPUs

Renders on Colab GPUs with Google's official [`colab` CLI](https://github.com/googlecolab/google-colab-cli).
A GitHub runner drives it, so it works from any Claude thread, with no browser or laptop open.

**Why not `colab-mcp`?** That server only pairs with a Colab tab in a browser *on the same machine* (it listens on
`localhost`). A cloud container has no signed-in browser, so it can't connect there. It is fine on a personal PC.

## Run a job from a Claude thread
```
git checkout -b colab/<name> origin/main
cp studio/colab/jobs/benchmark_toon3d.json colab_job.json     # edit it
git add colab_job.json && git commit -m "Colab job" && git push -u origin colab/<name>
```
The workflow **Colab GPU · run a render job** starts. When it ends it commits `colab_out/` (outputs and
`colab_log.txt`) to the same branch: read it there. Old `colab/` branches can be deleted on GitHub (threads can't delete branches).

## Job file
| Field | Meaning |
|---|---|
| `gpu` | One GPU or a list to try in order: `T4`, `L4`, `G4`, `A100`, `H100` |
| `max_minutes` | Hard stop, which caps the compute units spent |
| `setup` | `toon3d` (Blender in Python 3.13, ffmpeg) or `none` |
| `include` | Repo files and folders to send. Send only what is needed |
| `env`, `commands` | Bash, run from the repo root on the VM; the first failing command ends the job |
| `outputs` | Files and folders to bring back |

`look.use_gpu()` picks the GPU by itself, so film code needs no change.

## Measured (22 Dec 2026, free T4, Mangalyaan shot 01, 1080x1920, SPP 4)
| | Per frame |
|---|---|
| Before the fix in `look.use_gpu()` (denoise on Colab's 2-core CPU) | 41 s |
| After (denoise on the GPU, scene kept between frames) | 1.9 s |

Setup takes about 25 s. Same picture: SSIM 0.997 over the 30 encoded frames. This is a light space shot.

Big Head Tales (`terracotta_tomb`, 15 frames a shot, SPP 4, same code and settings, first frame left out):
| Shot | GitHub runner (4 vCPU) | Colab T4 | One machine against one |
|---|---|---|---|
| 04, the army pit | 9.5 s | 3.7 s | 2.5x faster |
| E1, the palace | 9.3 s | 2.0 s | 4.7x faster |

A whole film is different: GitHub renders it on up to 16 runners at once, and the free Colab tier gives one GPU.
So GitHub finishes a film sooner, while Colab uses far fewer Actions minutes.

Two jobs with the old code were followed by a few minutes of "Active assignments: 1", which later cleared.

## Limits
- Compute units are monthly. Every run logs the balance before and after.
- One job at a time. The VM is always released at the end, also after an error or a cancel.
- Only GPU work (Blender/Cycles) gains. The Remotion and storybook2d renders are CPU work.
- The GitHub runner waits during the job, so those minutes count toward the repo's Actions minutes.

## Sign-in (once, by the owner)
1. Open [Google Cloud Shell](https://shell.cloud.google.com) with the Google account that has the AI Pro plan, and run:
   ```
   gcloud auth application-default login --scopes=openid,https://www.googleapis.com/auth/cloud-platform,https://www.googleapis.com/auth/userinfo.email,https://www.googleapis.com/auth/colaboratory
   cat "$(gcloud info --format='value(config.paths.global_config_dir)')/application_default_credentials.json"
   ```
2. Save the printed JSON as the repo secret `COLAB_ADC_JSON` (Settings → Secrets and variables → Actions).

Never paste it in a chat: it is a login. `gcloud` insists on the `cloud-platform` scope, so it also opens that
account's Google Cloud projects. To revoke it: Google Account → Security → Third-party connections → Google Auth Library.
