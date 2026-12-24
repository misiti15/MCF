set -x
T=../data/tasks_test.json; R=$S/eng/runs
python3 drive.py $T $R/test_K0 3
KA_LAG=$CL:k1 python3 drive.py $T $R/test_K1 3
KA_LAG=$CL:k2 KA_OWN=$R/test_K0 python3 drive.py $T $R/test_K2 3
KA_QUOTES=leak python3 drive.py $T $R/test_LEAK 3
KA_QUOTES=leak_sip KA_LAG=$CL:k2 KA_OWN=$R/test_K0 python3 drive.py $T $R/test_LEAKSIP 3
KA_LAG=$CL:k3a python3 drive.py $T $R/test_K3a 3
KA_LAG=$CL:k3b python3 drive.py $T $R/test_K3b 3
echo ALLDONE
