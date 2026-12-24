# T039 (silverbolt): measure pedestrian speed per sim second vs RTF from existing recordings (analysis only, after T038)

Abdel asked how 0.5-velocity peds on jazz compare with sunstreaker at 0.25. Hypothesis (from jazz T045): pedsim moves peds at a
fixed **wall-clock** speed, so per sim second they move faster on slower PCs. Test it with data we already have; no sims, no deletions.

For each source below, from session bags (`/pedsim_simulator/pedsim_agents_data` + clock) or the summer CSV, compute per episode:
VMAX setting, RTF (sim Δ / wall Δ, from episodes.csv reset/begin rows or the bag header vs receive times), median ped speed per
**sim** second (position change / sim Δt, moving peds only, excluding the first 2 s), and the same per **wall** second.
- silverbolt pedsim_vmax 0.5 evals (Dec 8–10: v7, sg5 under `/root/share/evals/` `repeat_*_pedsim_vmax0.5` / campaign folders) — a sample of 10 episodes each is enough.
- silverbolt 0.25 runs today: T025/T027 (v2–v11), T035, T036, T037 (a sample).
- sunstreaker 0.25: the copy T029 downloaded (`~/il_share/ewan_nodyn_t029/t039b_sessions/`, sun_ff0 sessions) and T035's summer session.
If jazz's 0.5 evals (v3, v10, sg7) are on OneDrive, include a sample; else say so.
Output `ops/silverbolt/t039/ped_speed_vs_rtf.csv` and a scatter plot (sim-second ped speed vs RTF, coloured by VMAX), and in the report a
short table per source and a direct answer: per sim second, how do 0.5 peds on jazz/silverbolt compare with sunstreaker 0.25?
Does wall-clock ped speed stay ~constant (0.9×VMAX) across RTF? Scripts in `ops/silverbolt/t039/`.
