#!/bin/bash
# WB-QUEUE-1222 data + screen (run AFTER 16:05 ET: heavy GET-only Alpaca pulls). WBT = scratch dir of this round;
# root = detached worktree of the live trunk origin/claude/intraday-trading-system-witis4 @ decafa46; <= 2 worker processes
# for CPU steps. Locked block 2024-11-01..2025-02-28 never requested (fetch_new asserts it).
set -e
W=${WBT:?}; C=/home/user/MCF/research/wb_queue_1222/code; cd $W/root
python $C/fetch_new.py $W/m1 research/lab_symbols.txt 2024-09-16:2024-11-01,2025-03-01:2026-12-22 8   # every lab symbol, every session
python $C/build_new.py 2024-10-01 2                    # frames 2024-10 + 2025-03..2026-12 + context per month -> WBT/data
python $C/headtail.py $W/m1 $W/headtail.parquet 2      # 09:30-09:50 head rows (CWT09 trigger of NM1)
python $C/sigraw.py $W/raw 2                           # raw hits, every open month
python $C/adjcheck.py $W $W/m1                         # frame vs 1-minute consistency
WB_CACHE=$W/m1 python $C/screen.py $W/screen.json      # FIT screen (exit / frequency menu; all 5 parents proven)
echo STAGE DONE
