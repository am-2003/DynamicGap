cd /root/share/ewan_analysis_t038
B=/root/share/ewan_replicate_sunstreaker
P=$B/ewan_daniel_v2v11_partial/il_gap_selection/dgap_26-12-22_23-21-46_ewan_50ped_daniel_v2
V=$B/ewan_daniel_v3v11/il_gap_selection/dgap_26-12-23_08-52-03_ewan_50ped_daniel_v3
N=$B/ewan_daniel_noncomp/il_gap_selection/dgap_26-12-23_10-22-09_ewan_50ped_daniel_v2
python3 scripts/score_t038.py sun_ff03 $P out daniel_v2 > log_sun_ff03_v2.txt 2>&1
python3 scripts/score_t038.py sun_ff03 $V out daniel > log_sun_ff03_v3v11.txt 2>&1
python3 scripts/score_t038.py sun_ff0 $N out daniel > log_sun_ff0.txt 2>&1
python3 scripts/score_t038.py sun_ff03_v2v11full_extra $P out daniel > log_sun_ff03_full.txt 2>&1
python3 scripts/score_positions_v2_contacts.py $P out/t016_sun_v2v11full.csv daniel > log_t016_a.txt 2>&1
python3 scripts/score_positions_v2_contacts.py $V out/t016_sun_v3v11.csv daniel > log_t016_b.txt 2>&1
python3 scripts/score_positions_v2_contacts.py $N out/t016_sun_ff0.csv daniel > log_t016_c.txt 2>&1
echo ALLDONE > done.flag
