#!/bin/bash
PC=$(hostname -s); case $PC in jazz|mirage) SH=$HOME/aditya_il_share;; silverbolt) SH=$HOME/il_share;; esac
cp ops/jazz/ewan_analysis/score_t038.py $SH/final10/
docker exec il_aditya bash -c "ls /root/il_data/final10_walltest_${PC}_rec/video/video_done >/dev/null 2>&1 || echo 'NOT FINISHED YET'"
docker exec il_aditya bash -ic "cd /root/share/final10; d=\$(ls -d /root/il_data/final10_walltest_${PC}_rec/il_gap_selection/dgap_* | head -1); python3 score_t038.py walltest \$d wt_out >/dev/null 2>&1; python3 -c \"
import csv
R=list(csv.DictReader(open('wt_out/episodes_walltest.csv')))
for r in R: print(r['stage'][:48].ljust(50), r['episode'], r['result'], 'contacts', r['contacts'], 'min', r['min_ped_m'], 'time', r['duration_s'])
n=sum(int(r['contacts'])>0 for r in R); print('contact episodes: %d/%d' % (n, len(R)))
\"" 2>/dev/null | grep -v "no job control"
