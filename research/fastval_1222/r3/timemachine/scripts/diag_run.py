"""Mismatch causes for a run (baseline/diag.py). usage: diag_run.py RUNS TAG [lo hi]. Educational only."""
import glob, json, sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import post as PO
sys.path.insert(0, str(PO.FV / "baseline"))
import diag as DG
HERE = PO.HERE
runs, tag = Path(sys.argv[1]), sys.argv[2]
lo, hi = (sys.argv[3], sys.argv[4]) if len(sys.argv) > 4 else ("0", "9")
P = pd.read_parquet(HERE / f"out/pred_{tag}_VA.parquet")
P = P[(P.date >= lo) & (P.date <= hi)]
S = []
for f in glob.glob(str(runs / "*" / "20*" / "*.signals.csv.gz")):
    acc, day = f.split("/")[-3], f.split("/")[-2]
    if not (lo <= day <= hi):
        continue
    try:
        s = pd.read_csv(f)
    except pd.errors.EmptyDataError:
        continue
    s["account"] = acc; S.append(s)
S = pd.concat(S, ignore_index=True)
T = pd.concat([pd.read_csv(f) for f in glob.glob(str(runs / "tasks*.csv"))])
cv = T[["account", "day"]].drop_duplicates().rename(columns={"day": "date"}); cv["date"] = cv.date.astype(str)
cv = cv[(cv.date >= lo) & (cv.date <= hi)]
out = {}
for which in ("all",):
    for scope in ("all",):
        out[f"{which}/{scope}"] = DG.diagnose(P, S, cv, which=which, scope=scope)
tab, gap, rows = out["all/all"]
pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 60)
tab.to_csv(HERE / f"out/diag_{tag}_{lo}_{hi}.csv", index=False); rows.to_csv(HERE / f"out/diag_rows_{tag}_{lo}_{hi}.csv", index=False)
json.dump(gap, open(HERE / f"out/diag_gap_{tag}_{lo}_{hi}.json", "w"), indent=1, default=str)
print(tab.to_string()); print(gap)
