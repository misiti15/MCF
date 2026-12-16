#!/bin/bash
# WB-TOP25-1216 scoring prep + scoring (after PREREG is pushed). 2-year 1-minute bars only on raw-hit symbol-days.
set -e
W=${WBT:?}; cd $W/root
python $W/code/fetch_new.py $W/m1b $W/syms_b.txt 2024-09-30:2024-11-01,2025-03-01:2026-08-01 8 $W/days_b.parquet
python $W/code/merge_m1.py $W                                          # one cache WBT/m1
python $W/code/adjcheck.py $W                                          # full adjustment check -> adj_bad.parquet
# scoring (scorers, per parent subset, resumable): WB_WORKERS=2 python $W/code/score.py $W/prereg.json OUT.json --parents P1,P2
