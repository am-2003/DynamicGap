#!/bin/bash
# Score this PC's final9gc run (the 9 stages with goal clearance). Host. Writes share/final10/final9ps_<PC>_<time>/.
PC=$(hostname -s); case $PC in jazz|mirage) SH=$HOME/aditya_il_share;; silverbolt) SH=$HOME/il_share;; esac
cp ops/jazz/ewan_analysis/score_t038.py $SH/final10/
docker exec il_aditya bash -ic "cd /root/share/final10; O=final9ps_${PC}_\$(date +%H%M%S)
for run in final9ps; do R=/root/il_data/\${run}_${PC}_rec; [ -d \$R ] || { echo \"(no \$run run here)\"; continue; }
  ls \$R/video/video_done >/dev/null 2>&1 || echo \"\$run NOT FINISHED (scoring what is done)\"
  for d in \$R/il_gap_selection/dgap_*; do nice -n 19 python3 score_t038.py \$run \$d \$O >/dev/null 2>&1; done; done
python3 -c \"
import csv, glob, collections
EX = ()
R = [r for f in sorted(glob.glob('\$O/episodes_*.csv')) for r in csv.DictReader(open(f))]
S = collections.OrderedDict(); X = collections.OrderedDict()
for r in R: (X if r['stage'] in EX else S).setdefault(r['stage'], []).append(r)
pr = lambda s, L: print(s[:46].ljust(48), 'contact %2d/%2d' % (sum(int(r['contacts']) > 0 for r in L), len(L)), 'goal %2d' % sum(r['result'] == 'GOAL' for r in L), 'min %.2f' % min(float(r['min_ped_m']) for r in L))
print('== $PC final9 (peds shifted from the goal) stages'); [pr(s, L) for s, L in S.items()]
A = [r for L in S.values() for r in L]; print('TOTAL $PC contact episodes: %d/%d' % (sum(int(r['contacts']) > 0 for r in A), len(A)))
print('== excluded (not in the total)'); [pr(s, L) for s, L in X.items()]
\"" 2>&1 | grep -vE "job control|group ID"
