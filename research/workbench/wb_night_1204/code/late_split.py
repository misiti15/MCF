"""LATE1430-L copies: CHECK split at 2026-11-20 (start of the live window that motivated the remedy), per setup. Educational only."""
import json, sys
import pandas as pd
sys.path.insert(0, "/tmp/claude-0/s/804116598332/scratchpad/n1204/code")
from cardlib import card
P = json.load(open("w1/prereg_w1.json")); out = {}
for p, e in P.items():
    for c in e["copies"]:
        if c["wave"] != "W1-LATE1430L": continue
        S = pd.read_parquet(f"sp/scored/{p}.parquet")
        r = {}
        for nm, f in (("CHECK_pre1120", lambda x: x[x.date < "2026-11-20"]), ("CHECK_from1120", lambda x: x[x.date >= "2026-11-20"])):
            a = f(S[S["var"] == f"{p}||PARENT||CHECK"]); b = f(S[S["var"] == f"{p}||{c['id']}||CHECK"])
            r[nm] = dict(parent=card(a), copy=card(b))
        out[c["id"]] = r
        g = lambda d: f"{d.get('n')}/{d.get('avg')}"
        print(f"{c['id'][-50:]:50s} pre P {g(r['CHECK_pre1120']['parent'])} C {g(r['CHECK_pre1120']['copy'])} | from P {g(r['CHECK_from1120']['parent'])} C {g(r['CHECK_from1120']['copy'])}")
json.dump(out, open("w1/late_split.json", "w"), indent=1)
