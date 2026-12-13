# T003: parity check again with the fixed script (read-only)

The scenario lookup in parity_check.sh was wrong (it searched one folder only). Rerun:
1. `cp ops/parity_check.sh ~/il_share/parity_check.sh`
2. `docker exec il_aditya bash /root/share/parity_check.sh > ops/silverbolt/parity.txt 2>&1`
   then append the "## host" section exactly as in T000.
3. Report only: the scenario lines (are all 14 found, and in which folders), and anything that
   changed compared with T000. Change nothing.
