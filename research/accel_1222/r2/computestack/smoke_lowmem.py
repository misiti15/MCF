"""Dev smoke (low memory): E2 with _existing_keys stubbed (both paths) on one dev month. Educational only."""
import sys, runpy
sys.argv = ["e2.py"] + sys.argv[1:]
import os
sys.path.insert(0, sys.argv[1])
from mcf.research.generator import screen as S
calls = []
def stub(P, months=None, log=print, accounts=None, exclude_prefix="GEN-"):
    calls.append(1); import numpy as np
    return {"stub": np.arange(0, 1000, 7, dtype=np.int64)}, ["x"]
S._existing_keys = stub
runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "e2.py"), run_name="__main__")
print("stub calls", len(calls))
