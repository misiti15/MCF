"""Exactness check: FASTSIG stage-1 (lone, pruned) signals vs the full Session replay's signals of the same setup /
account / session (rruns/aslive, as tools/replay_aslive_signals.parquet). Not a live score.
Educational only - not financial advice."""
import glob
import json
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
B = HERE.parent.parent / "baseline"
which = sys.argv[1] if len(sys.argv) > 1 else "calibration"
sp = json.loads((B / "split.json").read_text())
names = set(sp[which]) if which != "all" else set(sp["calibration"] + sp["holdout"])
R = pd.read_parquet(B / "tools/replay_aslive_signals.parquet")
R = R[R.strategy.isin(names)]
rows = []
for f in sorted(glob.glob(str(HERE / "runs/*/20*/*.signals.csv.gz"))):
    acc, day = f.split("/")[-3], f.split("/")[-2]
    n = Path(f).name[: -len(".signals.csv.gz")]
    if n not in names:
        continue
    try:
        x = pd.read_csv(f)
    except pd.errors.EmptyDataError:
        x = pd.DataFrame(columns=["ts", "symbol", "status", "reason"])
    x = x.assign(account=acc, strategy=n)
    rows.append(x[["ts", "symbol", "status", "reason", "account", "strategy"]].assign(day=day))
L = pd.concat(rows, ignore_index=True)
done = set(zip(L.strategy, L.account, L.day))
st = set()
for f in glob.glob(str(HERE / "runs/*/20*/*.stats.json")):
    s = json.loads(Path(f).read_text())
    if s.get("enabled") and s["setup"] in names:
        st.add((s["setup"], s["account"], s["day"]))
R["day"] = R["day"].astype(str).str[:10]
R = R[[k in st for k in zip(R.strategy, R.account, R.day)]]
L = L[[k in st for k in zip(L.strategy, L.account, L.day)]]
key = ["strategy", "account", "day", "symbol", "ts"]
m = L.merge(R, on=key, how="outer", suffixes=("_fs", "_replay"), indicator=True)
BOOK = ("halted", "setup daily loss limit", "burst brake", "opposite side held", "lot cap", "twin held",
        "already in symbol", "max positions", "daily loss limit", "position mismatch")
rb = m.reason_replay.fillna("").str.lower()
m["replay_book"] = rb.str.contains("|".join(BOOK))
out = {"account_sessions": len(st), "signals_fs": int((m._merge != "right_only").sum()),
       "signals_replay": int((m._merge != "left_only").sum()),
       "both": int((m._merge == "both").sum()), "replay_only": int((m._merge == "right_only").sum()),
       "fs_only": int((m._merge == "left_only").sum()),
       "replay_only_reasons": m[m._merge == "right_only"].reason_replay.fillna("").str[:40].value_counts().head(15).to_dict(),
       "fs_only_reasons": m[m._merge == "left_only"].reason_fs.fillna("").str[:40].value_counts().head(15).to_dict(),
       "status_flips_on_both": int(((m._merge == "both") & (m.status_fs != m.status_replay)).sum()),
       "status_flip_examples": m[(m._merge == "both") & (m.status_fs != m.status_replay)][["reason_fs", "reason_replay"]]
       .fillna("").astype(str).apply(lambda r: r.reason_fs[:30] + " | " + r.reason_replay[:30], axis=1).value_counts().head(12).to_dict(),
       "per_setup": m.groupby("strategy")._merge.value_counts().unstack(fill_value=0).to_dict("index"),
       "note": "Educational only - not financial advice."}
json.dump(out, open(HERE / f"exact_{which}.json", "w"), indent=1, default=str)
print(json.dumps({k: v for k, v in out.items() if k != "per_setup"}, indent=1, default=str))
