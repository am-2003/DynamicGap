#!/bin/bash
# Score the latest final9rw test on this PC (host); prints per stage and total.
PC=$(hostname -s); case $PC in jazz|mirage) SH=$HOME/aditya_il_share;; silverbolt) SH=$HOME/il_share;; esac
cp ops/jazz/ewan_analysis/score_t038.py $SH/final10/
docker exec il_aditya bash -ic "cd /root/share/final10; R=\$(ls -d /root/il_data/final9rw_test_${PC}_* | grep -v log | tail -1); O=rw_out_\$(date +%H%M%S); echo \"run: \$R\"
for d in \$R/il_gap_selection/dgap_*; do python3 score_t038.py rw \$d \$O >/dev/null 2>&1; done
python3 -c \"
import csv, collections
R=list(csv.DictReader(open('\$O/episodes_rw.csv'))); S=collections.OrderedDict()
for r in R: S.setdefault(r['stage'], []).append(r)
for s, L in S.items(): print(s[:44].ljust(46), 'contact %d/%d' % (sum(int(r['contacts'])>0 for r in L), len(L)), 'goal %d' % sum(r['result']=='GOAL' for r in L), 'min %.2f' % min(float(r['min_ped_m']) for r in L))
print('TOTAL contact episodes: %d/%d' % (sum(int(r['contacts'])>0 for r in R), len(R)))
\"" 2>&1 | grep -vE "job control|group ID"
