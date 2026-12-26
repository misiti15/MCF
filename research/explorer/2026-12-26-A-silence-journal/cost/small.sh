cd /tmp/claude-0/-home-user-MCF/c478fa22-61fc-5bfc-9ed0-90fb08d322a1/scratchpad/cost; export PYTHONHASHSEED=0 GIT_NO_LAZY_FETCH=1 NAMES=300
for k in 1 2 3 4 5; do
 if [ $((k%2)) = 1 ]; then o="patched run"; else o="run patched"; fi
 for s in $o; do taskset -c 3 python -B -W ignore /home/user/mcf-research/research/explorer/2026-12-26-A-silence-journal/cost/measure.py $s gen 2026-12-16 exact 10:31 /tmp/claude-0/-home-user-MCF/c478fa22-61fc-5bfc-9ed0-90fb08d322a1/scratchpad/cost/sm_${s}_$k; done
done
