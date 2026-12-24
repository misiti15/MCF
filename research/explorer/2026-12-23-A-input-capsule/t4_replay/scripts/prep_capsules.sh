#!/bin/bash
# unpack capsules -> eng/roots/cap/<day>, frame store, prefilter keep-sets for every task (no scoring). usage: prep_capsules.sh DAY...
S=/tmp/claude-0/-home-user-MCF/eb9fdbf1-da90-55f4-a89d-075c91a83b7d/scratchpad; H=$(cd "$(dirname "$0")" && pwd); cd "$H"; export KA_ROOT=$S/eng/roots/cap PYTHONWARNINGS=ignore
for D in "$@"; do rm -rf "$KA_ROOT/$D"; python3 ../../t1_capsule/capsule.py unpack $S/capsules/capsule-$D.tar.zst $KA_ROOT/$D || exit 1; done
python3 make_tasks.py $KA_ROOT ../data/tasks_$TAG.json all "$@"
for D in "$@"; do python3 build_frames.py 3 $D; python3 drive.py ../data/tasks_$TAG.json $S/eng/runs/keep_$TAG 3 --keep-only --days $D; done
