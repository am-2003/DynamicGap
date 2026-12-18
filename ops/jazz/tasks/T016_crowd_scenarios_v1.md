# T016: generate the open-space crowd suite il_crowd_v1 (no sims)

Approved by Aditya: build environments with lots of pedestrians in open space, routes that get in the
robot's way, for him to test by hand (DynamicGap vs MGS). Do NOT start or stop any sim; he will launch it.
Don't delete files (move to /root/il_data/to_be_deleted if needed).

1. Get the generator from GitHub, branch snapshot_tool, commit 228eba0:
   `il_tools/il_crowd_scenarios` (https://raw.githubusercontent.com/am-2003/DynamicGap/228eba0/il_tools/il_crowd_scenarios).
   Put it in the container next to il_keep (`/root/arena_ws/src/planners/dynamic_gap/il_tools/`), chmod +x.
   Do not change the git checkout of dynamic_gap (copy the file only, like il_keep).
2. Pick the map: which map do the open 50-ped TRAINING scenarios use (the ones il_kept_v2 came from;
   check a few of their scenario/suite stages)? It must not be a shelves map and not an eval-only map.
   Default gru_learn. Report the map and its free area (m x m) from map.yaml + image.
3. Dry run with previews:
   `il_crowd_scenarios --name il_crowd_v1 --map <map> --peds 50,75,100,150 --layouts cross,oncoming,cluster,mixed --variants 1 --path-len 14 --timeout 180 --seed 0 --preview /root/share/crowd_v1_preview --dry-run`
   If it fails to find an open start-goal line, retry with `--band 2` then `--path-len 12` and say which.
4. Real run (same args, no --dry-run). It refuses to overwrite; if il_crowd_v1 exists, stop and report.
   Check the suite yaml loads (`python3 -c "import yaml;print(len(yaml.safe_load(open(P))['stages']))"`, expect 16)
   and that every scenario JSON parses and has the placed pedestrian count printed.
5. Copy the 16 preview PNGs + index.html to `~/ops_dynamicgap/ops/jazz/crowd_v1_preview/` (under 3 MB total).
6. Report: map, the printed table (stage, peds, placed, layout, length), warnings, files written, and the
   launch commands it printed (plain DynamicGap, and with man_gap:=true for MGS).
