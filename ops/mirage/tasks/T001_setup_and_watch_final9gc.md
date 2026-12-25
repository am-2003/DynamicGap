# T001: set up il_aditya on mirage (silverbolt's DynamicGap setup) and show the final9gc suite on the desktop

Aditya (12/25 14:25): "set up mirage and let me see the suite in the video on mirage". He wants to WATCH DynamicGap drive the
final 9-environment suite (goal-clear `_gc` stages) on mirage's own screen (:0), with the softmax labels and the purple plan,
like the stitched video. This is for viewing only: no counted results, nothing gets pooled with jazz/silverbolt.

Read `ops/AGENT.md` (mirage section) and `ops/mirage/done/T000_discover_mirage.md` first. Rules that matter here:
- Shared account `zzz`. **Never touch the `il` or `arena-arena_ws-arena-1` containers** (read-only `docker exec ... pgrep` checks only).
  Work only in your own `il_aditya` container, `~/aditya_il_share`, `~/aditya_il_data`, `~/ops_dynamicgap`.
- No sudo. No deletions anywhere (move things aside into a `_discarded/` folder if you must). Don't stop the old `gz sim` processes.
- No credentials in reports. Don't push anything except your report and files under `ops/mirage/`.

## Inputs
- `ops/mirage/kit/` (pushed from silverbolt by Aditya; `git pull` first). If it is missing, stop and report needs-human:
  "run `bash ops/mirage/make_kit_on_silverbolt.sh` on silverbolt". Check every file against `ops/mirage/kit/kit.md5`.
- `ops/final10/` scripts and scenarios (the build scripts make the `_gc` stages deterministically from repo files + the map).

## Steps
1. `docker exec il pgrep -af "roslaunch|gzserver|rosmaster"`: if anything runs in `il`, someone is using mirage: stop, report needs-human.
2. If there is no `il_aditya` yet: `mkdir -p ~/aditya_il_share ~/aditya_il_data` and create it as in T000 plan step 3
   (`docker run -dit --name il_aditya -e DISPLAY=:0 -v /tmp/.X11-unix:/tmp/.X11-unix -v ~/aditya_il_share:/root/share -v ~/aditya_il_data:/root/il_data ghcr.io/ivaros/il-arena:latest bash`).
3. Copy `ops/mirage/kit` to `~/aditya_il_share/kit` and, inside il_aditya, put each file in place, keeping a `.bak_mirage` copy of every
   file you replace (paths in `ops/mirage/make_kit_on_silverbolt.sh`):
   - `ped_agent.cpp`, `constants.py`, `dgap_local_planner_params.yaml`, rto `global_costmap_params.yaml`, `start_trials_t041_shadow.launch`;
   - dynamic_gap: do NOT move or delete the image's repo. Create branch `mirage_shadow` in it and copy the kit's tree over the working tree
     (`tar xzf ... -C /tmp/dgk && cp -a /tmp/dgk/dynamic_gap/. .../dynamic_gap/`), then commit locally as
     `mirage-local <mirage-local@localhost>` (never push). Compare with `kit/dynamic_gap_head.txt` / `dynamic_gap_status.txt`.
   - model to `/root/il_data/models/aditya_ewan_r0_retrain_seed2/`; `record_view.sh` next to the other copies the final10 scripts look for.
4. `cd /root/arena_ws && catkin build pedsim_ros dynamic_gap` (show the tail). Then run `ops/parity_check.sh` inside il_aditya and diff the
   setup lines against silverbolt's expectations: VMAX 0.25 | ped_agent 248032250af5 | costmap 1a4b11d6ecec | projection_operator false.
   If `/root/.bashrc_il` doesn't exist in the image, find what jazz/silverbolt source (see ops/final10/*_run.sh) and report the gap.
5. Build the goal-clear stages: from `~/ops_dynamicgap`, `bash ops/final10/final10_gc_build.sh` (PC = mirage → uses `final9gc_mirage.yaml`).
   All 9 `after` lines must show `peds_path_lt3m: 0`; it must end with `GC INSTALLED`.
6. `DISPLAY=:0 xhost +local:root` (Aditya has said the shared account is fine), then start the viewing run detached:
   `docker exec -d il_aditya bash /root/share/final10/final9gc_watch_mirage.sh`. Wait ~3 min, check the launch log for errors, that
   episodes advance, and the RTF (`rostopic echo -n1 /clock` vs wall twice ~30 s apart). Leave it running for Aditya to watch.
7. Report: what was installed (md5 table), build result, parity lines, the 9 gc lines, that the sim is up on :0, measured RTF, and the
   command to stop it (`docker exec il_aditya pkill -f "bin/[r]oslaunch"`). Push only the report.
