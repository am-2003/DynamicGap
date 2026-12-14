# T014: results table now
Status: done (read-only; the campaign was not touched and is still running)
When: 2026-12-14 18:05 EST on jazz (container clock = EST - 1 h)

## Done
- Ran `il_eval_compare <plan> --out /tmp/t014_cmp` in the container. It accepts a plan with missing stages, so I did not need to compute the tests separately.
- Counted exit -11 from each chunk's `launch.log`, and checked the running chunk against the kernel log.

## Results
All `repeat_*` folders under `pedsim_vmax0.25_projop_off` on jazz:

| stage | model | valid | success | timeouts | any_contact | contacts/ep | closest median (m) | time to goal (s) | chunks run | chunks with exit -11 |
|---|---|---|---|---|---|---|---|---|---|---|
| v7_50ped_bottom_right | base_bc (finished) | 142 | 142/142 (100%) | 0 | 118 (83.1%) | 2.93 | 0.281 | 46.7 | 6 | 2 (chunks 1, 5) |
| v7_50ped_bottom_right | hg_iwr_r14 (finished) | 156 | 156/156 (100%) | 0 | 116 (74.4%) | 2.34 | 0.390 | 38.6 | 7 | 3 (chunks 1, 2, 3) |
| sg5_35ped_shelves | base_bc (**partial**) | 97 | 95/97 (97.9%) | 2 | 73 (75.3%) | 2.54 | 0.415 | 62.0 | 12, plus chunk 13 running | 11 (all but chunk 3), plus chunk 13 |

- "Valid" leaves out aborted episodes and those cut off by a crash. "Success" means the goal was reached, not that the run was contact-free. Time to goal is the mean over successful episodes.
- Chunk 13 has no metrics yet, so none of its episodes are in the table. Its segfault is in the kernel log (17:44:22 EST, same address as in T013); `launch.log` does not show the exit code yet.

### v7: hg_iwr_r14 against base_bc (from `il_eval_compare`)
| model | episodes | success | timeouts | contacts_per_ep | any_contact | time_to_goal_s | path_m | closest_median_m | contacts_per_min | gap_switches_per_s | p_any_contact | p_closest | p_contacts | p_contacts_per_min | p_success | p_time |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base_bc | 142 | 1.0 | 0 | 2.93 | 0.831 | 46.7 | 29.5 | 0.281 | 3.76 | 1.05 | | | | | | |
| hg_iwr_r14 | 156 | 1.0 | 0 | 2.34 | 0.744 | 38.6 | 23.8 | 0.39 | 3.64 | 1.48 | 0.09 | 0.0012 | 0.034 | 0.67 | 1.0 | 0.0037 |

Tests are two-sided: Fisher exact for success and any contact, Mann-Whitney U for contacts/ep, closest and time, and an exact Poisson-rate test for contacts per minute. The p-values are not corrected for multiple tests.

- **hg_iwr_r14 is better on three measures:** it keeps further from pedestrians (p = 0.0012), reaches the goal sooner (p = 0.0037) and has fewer contacts per episode (p = 0.034, the weakest of the three).
- **No significant difference in episodes with any contact** (74% against 83%, p = 0.09) or in success (both 100%).
- **Contacts per minute are about the same** (3.64 against 3.76, p = 0.67). The lower count per episode may therefore mostly reflect shorter runs (23.8 m against 29.5 m mean path), not fewer contacts while driving.
- **Don't use the tool's "All stages pooled" rows yet.** They mix v7 and sg5 for base_bc but only v7 for hg_iwr_r14.

## Problems / needs
- **sg5 base_bc may end short of `min_valid: 130`.** It has 97 valid from 12 chunks (about 8 per chunk) and needs 33 more. Chunk 13 crashed 22 s after it started, so it will probably add none. At this rate it needs about 5 more chunks after 13, and the limit is 20 (10 planned + 10 extra), so it should just fit.
- After that, jazz still has sg5 hg_iwr_r14 to run, the last of its 4 jobs. Expect similar crash losses.
- The crash cause and fix options are in T013. Nothing needs a person right now.
- Output left in the container: `/tmp/t014_cmp/comparison.csv` and `comparison.md`.
