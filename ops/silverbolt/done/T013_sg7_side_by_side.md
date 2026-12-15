# T013: two side-by-side videos for sg7 (BC vs IWR), upload to GT OneDrive
Status: needs-human
When: 2026-12-15 11:16 EST on silverbolt

## Done
- Step 1 (pair checks): **done, both pairs pass.** Details below.
- Step 2 (make videos): **stopped.** All four source episode videos are completely black, so there is nothing to put side by side. I made no output videos and no `_frame.png` files.
- Steps 3–4 (upload, frame copy): **not done.** There was nothing to upload. I made no rclone call.
- Side effects:
  - Created the empty folder `~/il_share/review_sg7_vmax025/`.
  - Wrote 2 small PNG frames to the container's `/tmp/t013/`.
  - I started a read-only `blackdetect` scan over the screen recordings, but it was too slow, so I stopped it (killed my own loop in the container).
  - Nothing is running in `il_aditya` now.
  - No sims started, nothing deleted or moved.

## Results
### Pair checks (`metrics.csv` rows match the task numbers)
| pair | model | contacts | closest | time | video |
|---|---|---|---|---|---|
| A chunk05 ep 8 | base_bc | 11 | 0.408 m | 73.49 s | `videos/ep08_il_eval_sg7_35ped_shelves.mp4` |
| A chunk05 ep 8 | hg_iwr_r14 | 0 | 0.587 m | 62.99 s | `videos/ep08_...mp4` |
| B chunk10 ep 6 | base_bc | 0 | 0.719 m | 51.99 s | `videos/ep06_...mp4` |
| B chunk10 ep 6 | hg_iwr_r14 | 14 | 0.225 m | 67.99 s | `videos/ep06_...mp4` |

### Same start? Yes for both pairs
- `smartgap_scenario7.json` is byte-identical in all 4 sessions (md5 `fbfe7621...`).
- `episodes.csv` gives the same robot start `[3,2,0]` and goal `[27,23,0]` for every episode.
- All 35 pedestrians have a fixed `pos` and `waypoints` in the JSON, so the spawns and routes are identical.
- **Caveat:** the recorded `seed` differs between models:

  | chunk | BC seed | IWR seed |
  |---|---|---|
  | chunk05 | 1162482424 | 1243734589 |
  | chunk10 | 1109516638 | 414865425 |

  - `benchmark.py:581` makes the seed as suite seed XOR hash(run id), so it is different for every run.
  - With a scenario file, the only thing this RNG affects in the task generator is the pedestrian type. `pedsim_manager.py:46` picks `human/adult` or `human/elder` with p = 0.8/0.2 per pedestrian, overriding the type in the JSON.
  - So the same pedestrian can be an adult in one run and an elder in the other. Spawns, routes and `vmax` are the same.

### Source videos are black
- All four clips are 1280×1024, 10 fps, H.264, about 5 kb/s:
  - A: BC 87.6 s, IWR 74.8 s
  - B: BC 61.7 s, IWR 81.2 s
- ffmpeg `blackdetect` finds each clip black for its whole length (e.g. A/BC: `black_start:0 black_end:87.5`).
- BC chunk05's `screen.mp4` (17 min) is black except about 0.3 s near the start. That frame is the RViz "Initializing" splash.
- **Cause: RViz crashes at startup.** Every `launch.log` has:
  `rviz: .../OgreGLSupport.cpp:56: virtual void Ogre::GLSupport::initialiseExtensions(): Assertion 'pcVer && "Problems getting GL version string using glGetString"' failed.`
  - All 60 runs under `~/il_share/evals/pedsim_vmax0.25_projop_off/` show this (2 lines each).
  - So do all eval `launch.log` files I checked on this PC from 2026-11-01 on.
  - `~/il_share/evals/_failed_noGL_v7_base_bc` (2026-12-08) suggests this was hit before.
  - The metrics are unaffected: they don't depend on RViz.
  - But none of the vmax 0.25 eval videos or `collision_clips` on silverbolt are likely to show anything. I only checked the 4 clips and 1 `screen.mp4` directly.

## Problems / needs
- **needs-human: no usable video exists for these episodes.** I could make the two videos anyway, but they would be black panels with labels, so I did not create or upload anything. Options:
  1. Fix RViz GL in `il_aditya`, then re-record. The crash means RViz could not get an OpenGL context from the X display it was given. Things to check:
     - Is X access set for the eval display (`DISPLAY=:1 xhost +local:root`)?
     - Which `DISPLAY` does the campaign launcher pass? `:90`–`:93` also exist in `/tmp/.X11-unix`.
     - Does `glxinfo` work inside the container?

     The episodes cannot be replayed exactly: the pedestrian types are random and there is no run-to-run determinism. Re-running would produce new episodes, which is new eval work for Aditya to approve.
  2. Render top-down plots from each episode's `session_0.bag` (robot path, pedestrians, contacts) and use them as the side-by-side instead. This is a different deliverable and needs approval.
- Leftover: an empty `~/il_share/review_sg7_vmax025/`. I left it in place and uploaded nothing.
