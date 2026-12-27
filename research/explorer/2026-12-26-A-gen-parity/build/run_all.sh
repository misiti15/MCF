#!/bin/bash
# after the first build: patch, fill, recompute, calibrate, classes, validate. Educational only — not financial advice
export A11_S=$1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1; W=$(dirname $(realpath $0)); L=$A11_S/build_tmp; D=$(printf '2026-12-%s ' 02 03 04 07 08 09 10 11 14 15 16 17 18 21 22 23 24)
while pgrep -f "build_frames.py $1 2026" >/dev/null; do sleep 5; done
[ $(ls $1/frames/*.parquet | wc -l) = 17 ] || { echo "first build incomplete"; exit 1; }
echo $D | xargs -P 3 -n 1 python3 $W/build_frames.py $1 patch > $L/patch.log 2>&1 || exit 1
rm -rf $1/frames_v1 $1/pri_v1
echo $D | xargs -P 3 -n 1 python3 $W/build_frames.py $1 fill > $L/fill.log 2>&1 || exit 1
echo $D | xargs -P 3 -n 1 python3 $W/t1_classes/recompute.py > $L/rec.log 2>&1 || exit 1
cd $W/t1_classes && python3 calibrate.py > $L/calib.log 2>&1 && python3 classes.py > $L/classes.log 2>&1 && python3 ../validate.py > $L/validate.log 2>&1; echo done $? > $L/ALLDONE
