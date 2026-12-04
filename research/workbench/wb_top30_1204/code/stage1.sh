#!/bin/bash
# Stage 1 (1204 rebuild): frames + context (build_frames), head/tail rows (prep.one), raw hits per month. <= 2 workers.
set -e
W=/tmp/claude-0/s/804116598332/scratchpad/wbt; cd $W/root
until ! pgrep -f dl_hist.py >/dev/null; do sleep 10; done
python $W/code/dl_hist.py $W/root 4 $W/lab_symbols.txt >> $W/dl_hist.log 2>&1   # retry pass: skips existing files
echo "download done $(ls data/cache_hist/1Min | wc -l) files; $(cat data/cache_hist/failed.txt | wc -l) not ok"
python research/history2y/build_frames.py --workers 2 --context > $W/frames.log 2>&1; tail -2 $W/frames.log
python $W/code/headtail.py $W/root > $W/headtail.log 2>&1; tail -1 $W/headtail.log
python $W/code/sigraw.py $W/raw 2 > $W/sigraw.log 2>&1; tail -3 $W/sigraw.log; ls $W/raw | wc -l
echo STAGE1 DONE
