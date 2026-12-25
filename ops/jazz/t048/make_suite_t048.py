#!/usr/bin/env python3
"""T048: write hard_1224.yaml + part files (jazz / silverbolt balanced on expected sim time) + md5 list.
Reads pooled_t048.csv (pool_t048.py) and scenarios/ (make_hard_t048.py). usage: python3 make_suite_t048.py"""
import csv, hashlib, json, os

H = os.path.dirname(os.path.abspath(__file__))
OPS = os.path.abspath(os.path.join(H, '../../..'))
P = {r['stage']: r for r in csv.DictReader(open(os.path.join(H, 'pooled_t048.csv')))}
EP = 3
TIMEOUT = lambda st: 15.0 if st.startswith('col_') else 120.0  # = each stage's own timeout in amended_v6v11_canon_1224

def md5(p): return hashlib.md5(open(p, 'rb').read()).hexdigest()
def ev(st): r = P[st]; return f"{r['contact_eps']}/{r['episodes']} = {float(r['rate']):.0%} ({r['per_src']}), min {float(r['min_dist']):.2f} m"

KEEP = {  # stage -> what it is
    'col_headon_v6_1': 'T045 draft, T3 head-on (agent5 meets the robot at ~5.8 s every episode)',
    'dean_clusters_6x4_tight_sp0.65_v7_nogroups': "Dean's v7 without groups: eastbound 0.8 m/s wall vs westbound clusters on the robot's line (~10 s)",
    'amended_1224_10_boxedin_bc4v3bc8': 'T046 amended, boxed in (grown from T045 bc4/v3/bc8 drafts)',
    'amended_1224_9_pinned_v4bc7': 'T046 amended, pinned (grown from v4/bc7 drafts)',
    'amended_1224_5_nwstream_v11': 'T046 amended, v11 NW crossing stream at 7-8 m',
    'amended_1224_8_crossstream_v4bc7': 'T046 amended, crossing stream (v4/bc7)',
    'col_samedir_v11_1': 'T045 draft, T4 same-direction (reproduces as a crowd crossing, agent11)',
}
H1 = {
    'amended_1224_1_startcrowd_v6': 'start crowd: 3 clones each of agent49/38/14 (the 3 contacting peds)',
    'amended_1224_2_midcross_v6': 'middle crossing: 3 clones each of agent38/9',
    'col_stopped_v11_1': 'stopped-robot draft (contacts are crossings at ~10.5 s): 3 clones each of agent26/11',
    'col_singlecross_v6_2': 'single crossing (agent16 at ~5.5 s, both PCs): 3 clones of agent16',
}
M1 = ['dean_clusters_6x4_tight_sp0.65_v7_nogroups', 'amended_1224_10_boxedin_bc4v3bc8', 'amended_1224_9_pinned_v4bc7']

stages = []  # dict(name, file, peds, timeout, est_rate, est_sim_s, desc, src_path)
for st, d in KEEP.items():
    stages.append(dict(name=st, file=st + '.json', src=os.path.join(OPS, 'ops/jazz/t047/scenarios', st + '.json'),
                       timeout=TIMEOUT(st), rate=float(P[st]['rate']), sim=float(P[st]['mean_dur']), peds=int(P[st]['peds']),
                       desc=f"KEPT. {d}. Pooled {ev(st)}"))
for st, d in H1.items():
    n = st + '_h1'
    stages.append(dict(name=n, file=n + '.json', src=os.path.join(H, 'scenarios', n + '.json'), timeout=TIMEOUT(st),
                       rate=float(P[st]['rate']), sim=float(P[st]['mean_dur']), peds=int(P[st]['peds']),
                       desc=f"NEW, hardened once from {st} (pooled {ev(st)}): {d}, 0.9 m ahead / 0.9, 1.8 m behind on the same path; "
                            f"the same number of far peds removed. Untested; estimate = source rate"))
for st in M1:
    n = st + '_m1'
    stages.append(dict(name=n, file=n + '.json', src=os.path.join(H, 'scenarios', n + '.json'), timeout=TIMEOUT(st),
                       rate=float(P[st]['rate']), sim=float(P[st]['mean_dur']), peds=int(P[st]['peds']),
                       desc=f"NEW, {st} mirrored about x = 15.625 (left-right; robot yaw pi - yaw), all else equal (source pooled {ev(st)}). "
                            f"Untested; estimate = source rate"))
for s in stages:
    s['md5'] = md5(s['src']); s['est_s'] = EP * min(s['sim'], s['timeout'])

REMOVED = []
for st, r in P.items():
    if st in KEEP or st in H1: continue
    REMOVED.append(f"{st}: {ev(st)}" + (' (0 contacts in >= 5 episodes)' if int(r['contact_eps']) == 0 else ''))
REPLACED = [f"{st}: {ev(st)} -> replaced by {st}_h1" for st in H1]

# split: greedy on expected sim time (largest first), then peds ascending inside each part (RViz stale circles)
parts = {'jazz': [], 'silverbolt': []}; tot = {'jazz': 0.0, 'silverbolt': 0.0}
for s in sorted(stages, key=lambda s: -s['est_s']):
    k = min(tot, key=tot.get); parts[k].append(s); tot[k] += s['est_s']
order = {s['name']: i for i, s in enumerate(stages)}
for k in parts: parts[k].sort(key=lambda s: (s['peds'], order[s['name']]))
full = sorted(stages, key=lambda s: (s['peds'], order[s['name']]))

exp = sum(s['rate'] for s in stages) / len(stages)
exp_nodean = [s['rate'] for s in stages if not s['name'].startswith('dean')]
exp_known = [s['rate'] for s in stages if s['name'] in KEEP]

def stage_yaml(s):
    return (f"- name: {s['name']}\n  episodes: {EP}\n  robot: rto\n  map: gru_learn\n  tm_robots: scenario\n  tm_obstacles: scenario\n"
            f"  timeout: {s['timeout']}\n  config:\n    SCENARIO:\n      file: {s['file']}\n")

def header(title, lst, note):
    L = [f"# {title} (T048 jazz, 2026-12-24): {note}",
         "# Built by ops/jazz/t048/make_suite_t048.py. gru_learn, 3 episodes per stage, each stage's own timeout, peds ascending",
         "# (RViz stale circles). Setup as T044/T046/T047/T037: DynamicGap, static-map global planner, ff 0, VMAX 0.25, projop off.",
         "# Evidence = all runs of the identical scenario file (same md5) on jazz/silverbolt today: T047, T037, T046, T045, T036, T035,",
         "# T043/T044, T032 (ops/jazz/t048/pooled_t048.csv). Contact episode = >= 1 ped centre <= 0.55 m (score_t038).",
         "# Stages (peds, timeout, md5, est. sim s for 3 eps):"]
    for i, s in enumerate(lst, 1):
        L.append(f"#  {i:2d}. {s['name']} ({s['peds']} peds, {s['timeout']:.0f} s, md5 {s['md5'][:8]}, ~{s['est_s']:.0f} s): {s['desc']}")
    L.append(f"# Expected contact-episode rate of hard_1224 (mean of stage estimates): {exp:.0%}; without Dean's two stages "
             f"{sum(exp_nodean)/len(exp_nodean):.0%}; the 7 kept stages alone {sum(exp_known)/len(exp_known):.0%}.")
    L.append("# Removed from amended_v6v11_canon_1224 (rule: pooled rate < 40%, or 0 contacts in >= 5 episodes):")
    L += ["#   " + r for r in REMOVED]
    L.append("# Replaced by a hardened variant (30-40%; the original is removed, its _h1 goes in):")
    L += ["#   " + r for r in REPLACED]
    L.append("# Not mirrored: col_headon_v6_1 (100%) - its head-on ped spawns 1.5 m from the goal, fg3 would remove the situation.")
    return '\n'.join(L) + '\n'

def write(fn, title, lst, note):
    with open(os.path.join(H, fn), 'w') as f:
        f.write(header(title, lst, note)); f.write('stages:\n'); f.writelines(stage_yaml(s) for s in lst)

write('hard_1224.yaml', 'hard_1224', full, f'{len(full)} hard stages pruned/hardened from amended_v6v11_canon_1224')
for k in parts:
    write(f'hard_1224_part_{k}.yaml', f'hard_1224_part_{k}', parts[k],
          f'{len(parts[k])} of the {len(full)} hard_1224 stages for {k}, ~{tot[k]:.0f} s sim (other part ~{tot["jazz" if k != "jazz" else "silverbolt"]:.0f} s)')
with open(os.path.join(H, 'hard_1224_scenarios.md5'), 'w') as f:
    for s in full: f.write(f"{s['md5']}  {s['file']}\n")
for fn in ('hard_1224.yaml', 'hard_1224_part_jazz.yaml', 'hard_1224_part_silverbolt.yaml'):
    print(md5(os.path.join(H, fn)), fn)
print('parts', {k: (len(v), round(tot[k]), [s['name'] for s in v]) for k, v in parts.items()})
print(f'expected {exp:.1%}, no Dean {sum(exp_nodean)/len(exp_nodean):.1%}, kept-only {sum(exp_known)/len(exp_known):.1%}')
