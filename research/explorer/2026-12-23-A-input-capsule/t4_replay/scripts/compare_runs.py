"""Byte-compare the signals / trades / what-if / quote logs of two runs folders. usage: compare_runs.py A B. Educational only."""
import glob, sys
a, b = [x.rstrip("/") + "/" for x in sys.argv[1:3]]; n = bad = 0; diff = []
for p in ("*.csv.gz", "*.quotes.json"):
    for f in glob.glob(b + "*/*/" + p):
        n += 1
        if open(f, "rb").read() != open(f.replace(b, a, 1), "rb").read():
            bad += 1; diff.append(f[len(b):])
print("setup-sessions", len(glob.glob(b + "*/*/*.stats.json")), "files", n, "different", bad, diff[:10])
