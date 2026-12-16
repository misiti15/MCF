#!/bin/bash
# WB-TOP25-1216 prep (run order; <= 2 worker processes). WBT = this round's scratch dir; root = detached worktree of
# origin/claude/intraday-trading-system-witis4 (c15c6d19dd); data = history2y frames/context symlinked + 2026-12 merged.
set -e
W=${WBT:?}; cd $W/root
python $W/code/blocks.py $W                                            # parents' live blocks (MCF_ASOF=2026-12-17)
python $W/code/split.py $W $W/../jr1216                                # FIT / CHECK split, live records
python $W/code/etb.py $W/borrow research/ultimate_1119/top10/etb_rate.parquet
python $W/code/fetch_new.py $W/m1a research/lab_symbols.txt 2026-08-01:2026-12-17 8   # GET-only Alpaca SIP 1-minute
python $W/code/build_new.py 2026-12-01 2                               # frames 12-01..12-16 + context
python $W/code/frame_parity.py $W 2026-12-01 2026-12-02 2026-12-03    # overlap parity vs history2y frames
# (then: data/frames/month=2026-12 = old parts + new parts >= 12-04; data/context/month=2026-12 = old <= 12-03 + new >= 12-04)
python $W/code/sigraw.py $W/raw 2                                      # raw hits, every open month
python $W/code/adjcheck.py $W $W/m1a 2026-08-01                        # frame vs 1-minute adjustment check (live era)
WB_CACHE=$W/m1a python $W/code/screen.py $W/screen.json                # FIT screen
python $W/code/materialize.py $W/screen.json $W/prereg.json $W/stage   # copies + prereg.json
python $W/code/verify.py $W/prereg.json $W/stage > $W/verify.log       # module parity
python $W/code/write_prereg.py $W $W/stage/research/workbench/wb_top25_1216
echo STAGE1 DONE
