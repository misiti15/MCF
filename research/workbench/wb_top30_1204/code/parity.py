"""Replay-vs-live parity per parent (sessions from its first live day to 2026-12-03). Educational only."""
import json, sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
import evalx as E
SP = E.SP
split = json.load(open(SP / "split.json"))
tx = pd.read_pickle(SP.parent / "acct100k/tx.pkl")
H = E.load_hits(); H = H[H.date >= E.LIVE_FIRST]
T = []
for p, sp in split.items():
    t = E.build(H[(H.setup == p) & (H.date >= sp["first"])], {"parent": p}).assign(var=p)
    T.append(t)
T = pd.concat(T, ignore_index=True)
Sd = E.scored(E.walk_all(T))
Sd.to_parquet(SP / "replay_parents.parquet")
rows = []
for p, sp in split.items():
    r = Sd[Sd["var"] == p]; l = tx[(tx.strategy == p) & (tx.date <= "2026-12-03")]
    ks = set(zip(r.symbol, r.date)); kl = set(zip(l.symbol, l.date))
    a, b = E.stats(r), E.stats(l.assign(r=l.r))
    rows.append(dict(setup=p[:44], live_n=b["n"], replay_n=a["n"], live_avg=b["avg"], replay_avg=a["avg"],
                     live_symdays_in_replay=round(len(ks & kl) / max(1, len(kl)), 2)))
d = pd.DataFrame(rows)
d.to_csv(SP / "parity.csv", index=False)
print(d.to_string())
