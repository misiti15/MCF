#!/bin/bash
W=/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/fac1218/work/replay
cd $W/../../code; export MCF_REPLAY_STORE=$W/store PYTHONPATH=$PWD
for try in 1 2 3; do
 for set in A B; do
  DAYS=$(python -c "import json;m=json.load(open('$W/day_setups_$set.json'));print(' '.join(sorted(m)))")
  for d in $DAYS; do
   o=$W/runs_$set; [ -e $o/$d/stats.json ] && continue
   while [ $(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo) -lt 4000 ]; do sleep 20; done
   mkdir -p $o; mkdir $o/$d.lock 2>/dev/null || continue
   python $W/scripts/newsetup_replay.py $d $W/day_setups_$set.json $o 2>&1 | grep -v "::warning::setup" | tail -2
   rmdir $o/$d.lock
   echo "$set $d rc=${PIPESTATUS[0]} $(date +%H:%M)"
  done
 done
done
echo LOOP_DONE
