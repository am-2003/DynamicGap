# T045 part 1: collision types in DynamicGap contacts (v6/v11 first, then the other envs)

62 contacts (contact = robot–ped centre ≤ 0.55 m, score_t038.py):
- t029 `contacts_all.csv`, 43 contacts: jazz_ff0 5, sun_ff0 18, sun_ff03 15, silverbolt_ff0_nodyn 5.
- jazz T040 `jazz_ff0_rec`: 11 contacts (v6/v11 × 10).
- jazz T044 best case: 3 contacts.
- silverbolt T032 best case: 5 contacts.

Per-contact data is in `contacts_categorised.csv`, one row per contact. Its columns:
- env, run, episode, t, robot xy, distance from start and to goal;
- robot speed, heading, min and mean speed over the last 3 s, and turn over the last 3 s;
- ped speed and heading, relative heading, and the ped's bearing 1.5 s before;
- contact side, peds within 1.5 m and 3 m, boxed-in and crowd flags (T039b definitions);
- gap/trajectory switches, the distance from the global plan 2 s before to that ped, and the type.

Envs: v2–v11 = Ewan's `0_50ped_middle_start_vN`. bcN = stage N of best_case_MGS_scenarios_1221_v5:
- bc3 `il_crowd_v5a_035p_mixed_edge_1`
- bc4/bc5 `il_crowd_v5b_035p_route_scatter_0/1`
- bc7 `il_crowd_v1_050p_mixed_0_lite_fg3`
- bc8 `il_eval_v11_50ped_bottom_left_fg3`

## How the types were assigned
- **52 contacts with a bag** (jazz_ff0, sun_ff0, sun_ff03, T040, T044): the state is read from the session bag (`extract_contacts_t045.py`, `features_t045.py`).
  - Velocities are finite differences of positions in sim time, not the pedsim twist field (see the RTF note at the end).
  - The robot is holonomic and its odom yaw stays constant, so "heading" means the direction it is moving.
  - The approach is taken from the robot's and the ped's mean velocities over contact −2.5…−0.5 s.
- **Rules, applied in this order:**
  - T5: robot < 0.2 m/s at contact.
  - T3: relative heading ≥ 135°.
  - T4: relative heading < 45°.
  - Otherwise crossing: T1 if ≥ 3 peds within 1.5 m or boxed in during the 3 s before, else T2.
- **I checked the labels by eye** on one panel per contact (`contact_panels_1..3.png`: robot, contacting ped, other peds, and the global plan 2 s before).
- **silverbolt no-dyn (5 contacts, "no bag")**: the robot comes from silverbolt's own track (t029 npz). The peds come from jazz_ff0 in the same stage, episode 0, at the same time since reset.
  - This works because under ff 0 the peds ignore the robot and repeat within one PC to 0.1–0.4 m, and silverbolt's RTF (0.59) matches jazz's.
  - Check: the named contact ped lands 0.18–0.66 m from silverbolt's robot in 4 of 5 cases. The exception is v3 ep03 (2.25 m), which is typed from its clip.
  - Gap switches for these were read off the SWITCH counter in the clips (`nobag_frames/`).
- **silverbolt T032 (5 contacts in 3 episodes, no bag and no path)**: typed by eye from the clips (`nobag_frames/*_tile.jpg`) and the contact CSV.
- **Gap switches**: these sessions record no selected-gap stream, except T044, which has `/rto/manual_gap_sample`. Its selected-gap identity shows 0 switches in the 3 s before each of its 3 contacts.
  - For the rest, the CSV gives a proxy (`traj_switches_proxy_3s`): how many times the executed DynamicGap trajectory's end direction jumped more than 45° in the 3 s before.
  - It is typically 1–3, and up to 7 in crowds.

## Types: count per env

| type | total | v6 | v11 | v3 | v4 | v5 | v7 | v8 | v9 | bc3 | bc4 | bc5 | bc7 | bc8 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| T1 crowd crossing | 15 | 1 | **11** |  | 1 |  | 1 |  |  |  |  |  | 1 |  |
| T2 single crossing at speed | 12 | **6** |  | 2 |  | 1 |  | 1 |  |  | 1 | 1 |  |  |
| T3 head-on | 12 | 2 |  | 3 |  |  | 2 |  | 1 | 1 |  |  |  | 3 |
| T4 same-direction ped | 14 | **6** | **7** |  |  |  | 1 |  |  |  |  |  |  |  |
| T5 robot stopped, ped walks in | 9 | 3 | 3 |  | 1 |  | 1 |  |  |  |  |  | 1 |  |
| all | 62 | 18 | 21 | 5 | 2 | 1 | 5 | 1 | 1 | 1 | 1 | 1 | 2 | 3 |

## Types: count per run

| type | jazz_ff0 | jazz_ff0_rec (T040) | sun_ff0 | sun_ff03 | silverbolt_ff0_nodyn | jazz_bestcase (T044) | silverbolt_bestcase (T032) |
|---|---|---|---|---|---|---|---|
| T1 |  | 4 | 4 | 4 | 2 |  | 1 |
| T2 | 2 | 4 | 1 | 3 |  | 2 |  |
| T3 |  |  | 5 | 2 | 1 | 1 | 3 |
| T4 | 2 | 2 | 4 | 6 |  |  |  |
| T5 | 1 | 1 | 4 |  | 2 |  | 1 |
| all | 5 | 11 | 18 | 15 | 5 | 3 | 5 |

Mean values per type (bag contacts):

| type | robot m/s | ped m/s | peds ≤1.5 m | peds ≤3 m | boxed in (3 s) | contact length s | min m |
|---|---|---|---|---|---|---|---|
| T1 | 0.65 | 0.39 | 3.6 | 7.6 | 79% | 1.09 | 0.45 |
| T2 | 0.58 | 0.32 | 1.4 | 3.8 | 0% | 0.28 | 0.51 |
| T3 | 0.66 | 0.41 | 1.2 | 2.9 | 0% | 0.31 | 0.50 |
| T4 | 0.56 | 0.41 | 2.7 | 5.5 | 57% | 0.99 | 0.45 |
| T5 | 0.20 | 0.38 | 3.9 | 8.1 | 38% | 0.50 | 0.49 |

## The types

### T1 Crowd crossing: the robot squeezes through a stream of peds crossing its path (15)
The robot keeps driving at 0.6–0.75 m/s into a gap in a group of 3–5 peds walking across its path. A ped from the stream closes the gap and hits the robot's side, usually the left: 12 of 14. It is boxed in during the 3 s before in 79% of cases. These are the longest contacts (about 1 s; min distance 0.31–0.53 m).

**v11 is the signature case (11 contacts).** The robot goes west from (14.7, 13.4), then turns south towards (7.7, 7.7), straight across the westbound stream at x ≈ 7.5–8.5, y ≈ 11.5–12.5, t ≈ 15–25 s. agent26 is the contacting ped at this corner in sun_ff03 v11 (4 of 5 episodes), jazz T040 ep04 (T5) and ep08, and silverbolt ep00.
- v11: `t040_jazz_dgap_ff0_v11_ep02_contact_t17.6.mp4`, `t040_jazz_dgap_ff0_v11_ep08_contact_t25.0.mp4`, `t025_silverbolt_dgap_ff0_nodyn_v11_ep00_contact_t23.6.mp4`, `sun_ff03_v11_ep00.mp4`, `sun_ff0_v11_ep01.mp4`
- v6: `t040_jazz_dgap_ff0_v6_ep09_contact_t9.9.mp4` (2nd contact, t 20.4)
- other envs: `sun_ff03_v4_ep00.mp4`, `sun_ff0_v7_ep04.mp4`, `t032_silverbolt_bestcase_nodyn_il_crowd_v1_050p_mixed_0_lite_fg3_ep03_contact_t55.4.mp4`

### T2 Single ped crossing at speed: side cut-in in open space (12)
One ped (1–2 within 1.5 m, never boxed in) walks across the robot's line at 45–135°. The robot, at 0.45–0.75 m/s, keeps its line or swerves too late, and the ped clips its side, mostly the right. These are short grazes (about 0.3 s, min ≈ 0.51 m).

**In v6 (6 contacts)** this happens near the end of the route.
- T040 ep01/ep05 at t ≈ 29–32 s, 13 m from the start: a ped from the left near the goal.
- T040 ep02/ep06 at t ≈ 19 s, 8 m out, as the robot turns south: a ped from the right.

The two T044 best-case contacts (bc4, bc5) are this type too. There the global plan (static map) ran within 0.34–0.45 m of the ped 2 s before.
- v6: `t040_jazz_dgap_ff0_v6_ep05_contact_t32.2.mp4`, `t040_jazz_dgap_ff0_v6_ep02_contact_t19.1.mp4`, `t040_jazz_dgap_ff0_v6_ep06_contact_t18.9.mp4`, `jazz_ff0_v6_ep03.mp4`
- other envs: `sun_ff03_v3_ep01.mp4`, `sun_ff03_v5_ep02.mp4`, `t043_jazz_bestcase_nodyn_il_crowd_v5b_035p_route_scatter_1_ep02_contact_t18.2.mp4`, `t043_jazz_bestcase_nodyn_il_crowd_v5b_035p_route_scatter_0_ep03_contact_t49.7.mp4`

### T3 Head-on with one ped (12)
A lone ped walks straight at the robot, at a relative heading over 135°, often along the robot's own path. The robot drives at 0.55–0.75 m/s and side-steps too little or too late. These are short grazes at the front or left. They happen late in the route (about 12 m from the start on average).
- On jazz they appear only in the best-case envs. They are mostly sunstreaker (7 of 12): with its faster effective peds (RTF note), a ped closes the distance before DynamicGap reacts.
- bc8 (silverbolt T032) is one ped (agent23) walking up the robot's plan, giving 3 contacts in 2 s.
- v6: `sun_ff0_v6_ep02.mp4`, `sun_ff0_v6_ep03.mp4`
- other envs: `sun_ff0_v3_ep04.mp4`, `sun_ff03_v7_ep02.mp4`, `t043_jazz_bestcase_nodyn_il_crowd_v5a_035p_mixed_edge_1_ep00_contact_t36.5.mp4`, `t032_silverbolt_bestcase_nodyn_il_eval_v11_50ped_bottom_left_fg3_ep03_contact_t25.6.mp4`, `t027_silverbolt_dgap_ff0_nodyn_v3_ep03_contact_t29.3.mp4` (proxy weak, typed from the clip)

### T4 Same-direction ped: the robot turns or cuts into a ped walking its way, or the ped catches it (14)
The ped walks roughly the robot's way (within 45°). The contact happens in one of two ways:
- The robot turns across the ped's line (its motion direction changes ≥ 45° in the 3 s before in 9 of 14).
- The robot slows to let a group pass and the ped walks into it from behind or the side.

Half of these are boxed in, and the contacts last about 1 s. This type is found only in v6 and v11 (plus one in v7).
- In v11 it is the same corner as T1, but with the robot already partly turned south, so the westbound stream reaches it from behind-left.
- v6: `jazz_ff0_v6_ep00.mp4`, `jazz_ff0_v6_ep02.mp4`, `t040_jazz_dgap_ff0_v6_ep00_contact_t28.9.mp4`, `sun_ff03_v6_ep01.mp4`
- v11: `sun_ff03_v11_ep01.mp4`, `sun_ff03_v11_ep03.mp4`, `sun_ff0_v11_ep03.mp4` (2nd contact)
- other envs: `sun_ff0_v7_ep04.mp4` (2nd contact)

### T5 Robot stopped or hesitating in a crowd: the ped walks into it (9)
The robot brakes to below 0.2 m/s in a crowd (about 8 peds within 3 m, about 4 within 1.5 m), or dithers back and forth. A ped that does not avoid it (ff 0) walks into it.
- Early cases come from the start cluster: jazz_ff0 v6 ep01 at t 6.5 s and sun_ff0 v6 ep00 at t 5.9 s.
- Later cases happen at the v11 corner and in the bc7 crowd.
- This is the one type where the robot is not driving into the ped, so a planner can only avoid it by not stopping inside the stream.
- v6/v11: `jazz_ff0_v6_ep01.mp4`, `sun_ff0_v6_ep00.mp4`, `t040_jazz_dgap_ff0_v11_ep04_contact_t18.2.mp4`, `sun_ff0_v11_ep03.mp4`, `t027_silverbolt_dgap_ff0_nodyn_v6_ep00_contact_t19.9.mp4`
- other envs: `t027_silverbolt_dgap_ff0_nodyn_v4_ep03_contact_t31.0.mp4`, `sun_ff0_v7_ep03.mp4`, `t032_silverbolt_bestcase_nodyn_il_crowd_v1_050p_mixed_0_lite_fg3_ep01_contact_t64.0.mp4`

Clip folders:
- `jazz_ff0_*` and `sun_*`: `ops/jazz/ewan_analysis/clips/` (T038, one per episode).
- `t040_*`: `ops/jazz/ewan_v6v11_rec/clips/`.
- `t043_*`: `ops/jazz/bestcase_nodyn/clips/`.
- `t025/t027_*`: `ops/silverbolt/ewan_nodyn/clips/`.
- `t032_*`: `ops/silverbolt/bestcase_nodyn/clips/`.

## Cross-cutting observations
- **v6 vs v11.**
  - v11 contacts are crowd contacts at one corner: T1 + T4 + T5 make up 21 of 21.
  - v6 has two families. One is single peds crossing the route (T2) near the turn and near the goal. The other is same-direction and early-crowd contacts (T4, T5).
  - Head-on contacts (T3) are rare in v6/v11 and common in v3, v7 and the best-case envs.
- **Global plan.**
  - Ewan-env runs (jazz_ff0, sun, T040): the plan passed within 0.5 m of the contacting ped 2 s before in only 2 of 49 cases. Those runs had peds in the global costmap.
  - Static-map runs (T044): the plan passed within 0.5 m in all 3 of 3 (0.34–0.49 m). There the global plan leads the robot into the ped, and DynamicGap has to deviate locally.
- **The robot drives into the contact** in 53 of 62 contacts (T1–T4; 40 of the 49 with speeds are at 0.45–0.75 m/s). Only T5 has a stationary robot.
- **RTF changes ped speed (important for comparing PCs and envs).**
  - Pedsim advances in wall time, so per sim second the peds move farther when the sim runs slower. The twist field reads 0.22 m/s everywhere.
  - Measured ped speed: about 0.36 m/s on jazz (RTF 0.57–0.58) and about 0.52 m/s on sunstreaker (RTF 0.39–0.40, from episodes.csv), with 50 peds.
  - In T045's run the 35-ped bc stages ran at RTF 0.94–0.99.
  - This explains why the sunstreaker runs show more head-on and crowd contacts and why their peds are about 2.5–2.9 m ahead of jazz's at t ≈ 15–20 s. It should be fixed (or at least held constant) before comparing PCs.
- Within one PC, ped motion under ff 0 is repeatable: 0.04–0.15 m median between episodes. That is why the same ped hits the robot repeatedly, e.g. agent34 in T040 v6 ep00 and ep01, and agent26 in v11.
