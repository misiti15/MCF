#!/bin/bash
# Educational only — not financial advice. Queue of the B6 replays, P at once. usage: run_queue.sh S P < list of "ACCOUNT DAY ARM"
S=$1; P=$2; H=$(dirname $(readlink -f $0)); cd $S/rig
xargs -P $P -L 1 bash -c 'PYTHONHASHSEED=0 python -W ignore '$H'/run_arm.py '$S' $0 $1 $2 > out/$0_$1_$2.log 2>&1 || echo "FAILED $0 $1 $2" >> out/failed.txt'
