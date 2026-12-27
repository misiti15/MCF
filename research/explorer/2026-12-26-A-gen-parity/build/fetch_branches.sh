#!/bin/bash
# frozen setups, earnings, polls of 9 accounts from the data branches (blobless depth-1 fetch). usage: fetch_branches.sh SCRATCH. Educational only — not financial advice
S=$1; G=$S/build_tmp/g.git; git init -q --bare $G; cd $G; git remote add origin $(git -C /home/user/MCF remote get-url origin); git config remote.origin.promisor true; git config remote.origin.partialclonefilter blob:none
for a in primary testing testing2 gen livelab explore1 testingd testinge testingf; do
 b=mcf-data-$a; [ $a = primary ] && b=mcf-data; git fetch -q --depth 1 --filter=blob:none origin +$b:refs/heads/$a; p=""
 for d in 02 03 04 07 08 09 10 11 14 15 16 17 18 21 22 23 24; do p="$p setups/2026-12-$d.json earnings/2026-12-$d.json polls/2026-12-$d"; done
 mkdir -p $S/live/$a $S/polls/$a $S/build_tmp/x; git archive $a $p | tar x -C $S/build_tmp/x; mv $S/build_tmp/x/setups $S/build_tmp/x/earnings $S/live/$a/; mv $S/build_tmp/x/polls $S/polls/$a/; rm -r $S/build_tmp/x
done; rm -rf $G
