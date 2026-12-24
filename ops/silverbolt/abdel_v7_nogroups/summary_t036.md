# T036 silverbolt: Dean's v7 without groups, DynamicGap, 10 episodes (per episode)

Contact = robot-to-ped centre <= 0.55 m (score_t038). Side = robot y where its path first crosses x = 14.4 (north if > 12).

| ep | result | time s | contacts | contact s | first contact: t, ped, min m, robot m/s | closest contact: ped, min m, robot m/s at min | side (y at x=14.4, t) | robot max x | end (x, y) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | TIMEOUT | 121.0 | 21 | 37.63 | 9.74, agent2, 0.031, 0.63 | agent38, 0.019, 0.28 | bottom (10.0, 15.77 s) | 30.67 | (29.97, 18.45) |
| 1 | GOAL | 27.5 | 1 | 12.0 | 9.82, agent35, 0.042, 0.46 | agent35, 0.042, 0.78 | bottom (11.63, 15.33 s) | 19.99 | (19.62, 12.63) |
| 2 | GOAL | 21.0 | 1 | 6.45 | 9.99, agent20, 0.154, 0.72 | agent20, 0.154, 0.76 | bottom (11.97, 15.38 s) | 18.58 | (18.58, 12.11) |
| 3 | GOAL | 25.0 | 1 | 12.08 | 9.78, agent1, 0.021, 0.67 | agent1, 0.021, 0.78 | bottom (9.63, 15.36 s) | 19.1 | (19.1, 11.43) |
| 4 | GOAL | 66.0 | 9 | 17.07 | 11.97, agent37, 0.529, 0.75 | agent40, 0.349, 0.59 | north (15.52, 15.01 s) | 30.54 | (20.35, 12.53) |
| 5 | GOAL | 21.5 | 3 | 5.12 | 12.77, agent21, 0.072, 0.42 | agent21, 0.072, 0.75 | bottom (11.23, 15.54 s) | 18.79 | (18.79, 11.83) |
| 6 | GOAL | 69.0 | 4 | 3.46 | 9.83, agent7, 0.024, 0.55 | agent7, 0.024, 0.8 | bottom (11.32, 63.13 s) | 18.74 | (18.74, 11.9) |
| 7 | GOAL | 29.0 | 1 | 10.09 | 9.92, agent36, 0.054, 0.27 | agent36, 0.054, 0.87 | north (14.02, 15.28 s) | 18.49 | (18.49, 12.05) |
| 8 | GOAL | 24.5 | 1 | 12.35 | 9.71, agent20, 0.055, 0.59 | agent20, 0.055, 0.8 | bottom (11.35, 15.07 s) | 19.37 | (19.37, 11.27) |
| 9 | GOAL | 70.0 | 7 | 31.11 | 10.95, agent39, 0.408, 0.73 | agent40, 0.177, 0.31 | north (15.0, 15.21 s) | 30.67 | (20.13, 12.49) |

Total: 9/10 GOAL, 10/10 episodes with contact, 49 contacts; mean time (goal) 39.3 s. North 3, bottom 7.
