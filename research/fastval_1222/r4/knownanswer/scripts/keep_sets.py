"""Speed path (Addendum B): per task, the symbols on which the setup can act, from LEAK-FREE engine sources only:
the as-traded Session replay signals (rruns/aslive, full live universe, every setup it ran that account-session) and
earlier FASTSIG lone-run signals (r2 fastsig, r3 timemachine, r3 walkfwd) of the same setup and session in any account.
Masks do not depend on quotes, so the union is a superset of where the quote-blind engine can signal. Tasks with no
source run the full prefilter. Live journals are never used here. Educational only - not financial advice."""
import glob, json
from pathlib import Path
import pandas as pd
SP = Path("/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad")
KA = SP / "fastval/r4/knownanswer"
T = json.load(open(KA / "data/tasks_all.json"))
want = {(s, d) for s, a, d in T}
src = {}          # (setup, day) -> set(symbols); ran[(setup, day)] = True when some source ran it
ran = set()
for st in glob.glob(str(SP / "rruns/aslive/*/20*/stats.json")):
    acc, day = st.split("/")[-3], st.split("/")[-2]
    setups = set(json.load(open(st)).get("setups") or [])
    hit = {s for s in setups if (s, day) in want}
    if not hit:
        continue
    try:
        sg = pd.read_csv(Path(st).parent / "signals.csv.gz", usecols=["strategy", "symbol"])
    except Exception:
        continue
    for s in hit:
        ran.add((s, day))
        src.setdefault((s, day), set()).update(sg.symbol[sg.strategy == s].astype(str))
for pat in ("fastval/r2/fastsig/runs*/*/20*/*.signals.csv.gz", "fastval/r3/timemachine/runs_*/*/20*/*.signals.csv.gz",
            "fastval/r3/walkfwd/runs/*/20*/*.signals.csv.gz"):
    for f in glob.glob(str(SP / pat)):
        day = f.split("/")[-2]; s = f.split("/")[-1][:-len(".signals.csv.gz")]
        if (s, day) not in want:
            continue
        ran.add((s, day))
        try:
            x = pd.read_csv(f, usecols=["symbol"])
            src.setdefault((s, day), set()).update(x.symbol.astype(str))
        except Exception:
            pass
n_keep = 0; rest = []
for s, a, d in T:
    if (s, d) in ran:
        o = KA / "keep" / a / d; o.mkdir(parents=True, exist_ok=True)
        pd.DataFrame({"symbol": sorted(src.get((s, d), set()))}).to_csv(o / f"{s}.csv", index=False)
        n_keep += 1
    else:
        rest.append([s, a, d])
json.dump(rest, open(KA / "data/tasks_rest.json", "w"))
r = pd.DataFrame(rest, columns=["s", "a", "d"])
print("keep-from tasks", n_keep, "rest (full prefilter)", len(rest), r.groupby("a").size().to_dict(), r.d.nunique())
