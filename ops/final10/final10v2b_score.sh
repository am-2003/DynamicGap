#!/bin/bash
# score this PC's final10 v2 run (host); writes /root/share/final10/v2b_out_<PC>/ and prints per-episode + per-stage
PC=$(hostname -s); R=/root/il_data/final10v2b_${PC}_rec
cd ~/ops_dynamicgap && cp ops/jazz/ewan_analysis/score_t038.py ~/il_share/final10/ 2>/dev/null; cp ops/jazz/ewan_analysis/score_t038.py ~/aditya_il_share/final10/ 2>/dev/null
docker exec il_aditya bash -c "ls $R/video/video_done >/dev/null 2>&1 || echo 'NOT FINISHED YET (scoring what is done)'"
docker exec il_aditya bash -ic "cd /root/share/final10; O=v2b_out_${PC}_\$(date +%H%M%S); for d in $R/il_gap_selection/dgap_*; do python3 score_t038.py v2b$PC \$d \$O >/dev/null 2>&1; done; python3 -c \"
import csv, collections
R=list(csv.DictReader(open('\$O/episodes_v2b$PC.csv'))); S=collections.OrderedDict()
for r in R: S.setdefault(r['stage'], []).append(r)
for s, L in S.items(): print(s[:44].ljust(46), 'contact %d/%d' % (sum(int(r['contacts'])>0 for r in L), len(L)), 'goal %d' % sum(r['result']=='GOAL' for r in L), 'min', min(float(r['min_ped_m']) for r in L))
n=sum(int(r['contacts'])>0 for r in R); print('TOTAL contact episodes: %d/%d' % (n, len(R)))
\"" 2>&1 | grep -vE "job control|group ID"
