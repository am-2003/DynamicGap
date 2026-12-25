#!/usr/bin/env python3
"""T048: pool per-stage evidence for the 25 scenario files of amended_v6v11_canon_1224 over every
run of the identical file (md5 checked in T037/T047) on jazz/silverbolt with today's setup.
Contact episode = >=1 contact (ped centre <= 0.55 m, score_t038). CUT_OFF episodes are excluded.
RTF per episode = d(sim)/d(wall) between consecutive resets of the same stage (raw episodes.csv);
for silverbolt T037 (no raw episodes.csv uploaded) the per-stage RTF reported in T037 is used."""
import csv, collections, json, os, statistics, sys

OPS = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../..'))
H = os.path.dirname(os.path.abspath(__file__))

SUITE = [  # scenario file -> (suite stage name, source group)
    ('amended_1224_1_startcrowd_v6.json', 'T046 amended'), ('amended_1224_2_midcross_v6.json', 'T046 amended'),
    ('amended_1224_3_latecross_v6.json', 'T046 amended'), ('amended_1224_4_turncross_v6.json', 'T046 amended'),
    ('amended_1224_5_nwstream_v11.json', 'T046 amended'), ('amended_1224_6_cornerstop_v11.json', 'T046 amended'),
    ('amended_1224_7_swcross_v11.json', 'T046 amended'), ('amended_1224_8_crossstream_v4bc7.json', 'T046 amended'),
    ('amended_1224_9_pinned_v4bc7.json', 'T046 amended'), ('amended_1224_10_boxedin_bc4v3bc8.json', 'T046 amended'),
    ('col_singlecross_bc5_1.json', 'T045 draft'), ('col_headon_v6_1.json', 'T045 draft'),
    ('col_samedir_v11_1.json', 'T045 draft'), ('col_stopped_v11_1.json', 'T045 draft'),
    ('col_crowdcross_v11_2.json', 'T045 draft'), ('col_singlecross_v6_2.json', 'T045 draft'),
    ('dean_clusters_6x4_tight_sp0.65_v7_nogroups.json', 'Dean v7 nogroups'),
    ('canon_summer_2500_trapped.json', 'summer canon'), ('canon_summer_2658_dense.json', 'summer canon'),
    ('canon_summer_3533_dead_end.json', 'summer canon'),
    ('il_crowd_v5a_035p_mixed_edge_1.json', 'best_case v5'), ('il_crowd_v5b_035p_route_scatter_0.json', 'best_case v5'),
    ('il_crowd_v5b_035p_route_scatter_1.json', 'best_case v5'), ('il_crowd_v1_050p_mixed_0_lite_fg3.json', 'best_case v5'),
    ('0_50ped_middle_start_v11_fg3.json', 'best_case v5'),
]
FILES = {f for f, _ in SUITE}

# T037 per-stage RTF from the T037 report (50-ped 0.58-0.61, 35-ped 0.92-0.97, Dean 0.76)
T037_RTF = {'dean_clusters_6x4_tight_sp0.65_v7_nogroups.json': 0.76}

def peds(fn):
    p = os.path.join(OPS, 'ops/jazz/t047/scenarios', fn)
    d = json.load(open(p))
    return len(d['obstacles']['dynamic'])

def read_raw(path):
    # files are concatenations with repeated headers
    lines = open(path).read().splitlines()
    hdr = lines[0]; body = [l for l in lines if l != hdr]
    return csv.DictReader([hdr] + body)

def rtf_map(path):
    rows = [r for r in read_raw(path) if r['event'] == 'reset']
    out = {}
    for a, b in zip(rows, rows[1:]):
        if a['scenario_file'] != b['scenario_file']:
            continue
        dw = float(b['wall_time']) - float(a['wall_time']); ds = float(b['sim_time']) - float(a['sim_time'])
        if dw > 0 and ds > 0:
            out[(a['scenario_file'], round(float(a['sim_time']), 1))] = ds / dw
    return out

SOURCES = [  # (label, scored csv, raw csv or None, scenario column)
    ('T047 jazz', 'ops/jazz/t047/results/episodes_jazz_merged_canon.csv', 'raw/jz_t047_episodes.csv'),
    ('T037 silverbolt', 'ops/silverbolt/t037/results/episodes_t037_combined.csv', None),
    ('T046 jazz', 'ops/jazz/t046/results/episodes_jazz_t046.csv', 'raw/jz_t046_episodes.csv'),
    ('T045 jazz', 'ops/jazz/t045/episodes_jazz_t045.csv', 'raw/jz_t045_episodes.csv'),
    ('T036 silverbolt', 'ops/silverbolt/abdel_v7_nogroups/episodes_silverbolt_abdel_v7_nogroups.csv', 'raw/sb_t036_episodes.csv'),
    ('T035 silverbolt', 'ops/silverbolt/t035/results/t035_canon_summer_episodes.csv', 'raw/sb_t035_episodes.csv'),
    ('T043/T044 jazz', 'ops/jazz/bestcase_nodyn/episodes_jazz_bestcase_nodyn.csv', 'raw/jz_t044_episodes.csv'),
    ('T032 silverbolt', 'ops/silverbolt/bestcase_nodyn/episodes_silverbolt_bestcase_nodyn.csv', 'raw/sb_t032_episodes.csv'),
]
T035_FILE = {'canon_summer_2500_trapped': 'canon_summer_2500_trapped.json', 'canon_summer_2658_dense': 'canon_summer_2658_dense.json',
             'canon_summer_3533_dead_end': 'canon_summer_3533_dead_end.json'}

def main():
    eps = []
    for label, scored, raw in SOURCES:
        rt = rtf_map(os.path.join(H, raw)) if raw else {}
        for r in csv.DictReader(open(os.path.join(OPS, scored))):
            fn = r.get('scenario') or T035_FILE.get(r['stage'])
            if fn not in FILES:
                continue
            res = r.get('result')
            if res == 'CUT_OFF':
                continue
            rs = round(float(r['reset_sim_time']), 1)
            rtf = rt.get((fn, rs))
            if rtf is None and label.startswith('T037'):
                rtf = T037_RTF.get(fn) or (0.95 if peds(fn) <= 35 else 0.60)
            eps.append(dict(src=label, file=fn, result=res, contacts=int(float(r['contacts'] or 0)),
                            min_ped=float(r['min_ped_m']), dur=float(r['duration_s']), rtf=rtf,
                            first=r.get('first_contact_s', '')))
    by = collections.OrderedDict((f, []) for f, _ in SUITE)
    for e in eps:
        by[e['file']].append(e)
    rows = []
    for f, grp in SUITE:
        E = by[f]
        n = len(E); c = sum(e['contacts'] > 0 for e in E)
        rt = [e['rtf'] for e in E if e['rtf']]
        rows.append(dict(stage=f[:-5], group=grp, sources='; '.join(sorted({e['src'] for e in E})),
                         peds=peds(f), episodes=n, contact_eps=c, rate=c / n if n else 0,
                         contacts=sum(e['contacts'] for e in E), min_dist=min(e['min_ped'] for e in E),
                         timeouts=sum(e['result'] == 'TIMEOUT' for e in E),
                         mean_rtf=statistics.mean(rt) if rt else None,
                         mean_dur=statistics.mean(e['dur'] for e in E),
                         per_src=' '.join(f"{s.split()[0]}:{sum(x['contacts']>0 for x in E if x['src']==s)}/{sum(1 for x in E if x['src']==s)}"
                                          for s in sorted({e['src'] for e in E}))))
    with open(os.path.join(H, 'pooled_t048.csv'), 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    with open(os.path.join(H, 'pooled_episodes_t048.csv'), 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(eps[0])); w.writeheader(); w.writerows(eps)
    print('| stage | source | peds | eps | contact eps | rate | contacts | min dist m | timeouts | mean RTF | per run |')
    print('|---|---|---|---|---|---|---|---|---|---|---|')
    for r in rows:
        print(f"| {r['stage']} | {r['group']} | {r['peds']} | {r['episodes']} | {r['contact_eps']} | {r['rate']:.0%} | {r['contacts']} | "
              f"{r['min_dist']:.2f} | {r['timeouts']} | {r['mean_rtf']:.2f} | {r['per_src']} |")
    tot = sum(r['episodes'] for r in rows); tc = sum(r['contact_eps'] for r in rows)
    print(f"\ntotal {tc}/{tot} = {tc/tot:.0%}")

if __name__ == '__main__':
    main()
