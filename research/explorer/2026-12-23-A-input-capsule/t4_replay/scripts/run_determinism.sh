until grep -q ALLDONE $S/eng/runs/t4_arms.log; do sleep 5; done
export PYTHONWARNINGS=ignore
export KA_ROOT=$S/eng/roots/brtest
python3 build_frames.py 3 2026-12-22
python3 drive.py $S/eng/runs/det_tasks.json $S/eng/runs/det_branch 3
export KA_ROOT=$S/eng/roots/cap KA_NET=0
python3 drive.py $S/eng/runs/det_tasks.json $S/eng/runs/det_cap 3
python3 compare_runs.py $S/eng/runs/det_cap $S/eng/runs/det_branch
python3 compare_runs.py $S/eng/runs/test_K0 $S/eng/runs/det_cap
echo DETDONE
