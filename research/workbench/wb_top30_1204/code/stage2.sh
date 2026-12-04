#!/bin/bash
# Stage 2: module parity (1 process) beside scoring (2 workers), resumable per parent.
W=/tmp/claude-0/s/804116598332/scratchpad/wbt; WT=/tmp/claude-0/s/804116598332/scratchpad/wbtop30
until grep -q "STAGE1 DONE" $W/stage1.log; do sleep 15; done
cd $W/root
( python $W/code/verify.py $W/prereg.json $WT > $W/verify_all.log 2>&1; python $W/code/verify.py $W/prereg_gy.json $WT > $W/verify_gy.log 2>&1; echo VERIFY DONE >> $W/verify_gy.log ) &
WB_WORKERS=2 python $W/code/score.py $W/prereg.json $W/results_v1.json > $W/score.log 2>&1; echo "score exit $?"
WB_WORKERS=2 python $W/code/score.py $W/prereg_gy.json $W/results_gy.json > $W/score_gy.log 2>&1; echo "score_gy exit $?"
wait
echo STAGE2 DONE
