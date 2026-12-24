"""Exploratory: Testing A-H seat audit with and without skips where only the setup's OWN lots held the symbol. Live, run 1.
Educational only - not financial advice.   python3 selfcap.py <scratchpad root>"""
import json, os, sqlite3, sys
from collections import Counter
import pandas as pd
R = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__))
AH = dict(H="primary", G="testing", A="testing2", B="explore1", C="livelab", D="testingd", E="testinge", F="testingf")
L = pd.read_csv(HERE + "/../t1_ledger/ledger.csv"); out = {}; moved = Counter(); agree = tot = 0
for k, a in AH.items():
    c = sqlite3.connect(f"file:{R}/data/tree/{a}/journal.db?mode=ro", uri=True)
    q = [(d, s, r, json.loads(i) if i and r in ("lot cap", "opposite side held", "twin held") else {}) for d, s, r, i in
         c.execute("select day,strategy,reason,info from signals where run_id=1 and day>='2026-11-27'")]
    days = sorted({x[0] for x in q} | set(L.date))
    for _, row in L[(L.account == k)].iterrows():
        W = [d for d in days if d < row.date][-5:]; n = Counter(); sk = Counter(); se = Counter()
        for d, s, r, i in q:
            if d not in W: continue
            n[s] += 1
            if r in ("lot cap", "opposite side held", "twin held"):
                sk[s] += 1; se[s] += set(i.get("held_by") or []) != {s}
        def fail(x):
            N = sum(n.values()); m = 10 if row.date >= "2026-12-23" else 1
            return [round(100 * sum(x.values()) / N, 2), sum(x.values()) / N > .01, [f"{s[:28]} {x[s]}/{n[s]}" for s in n if n[s] >= m and x[s] / n[s] > .05]]
        A, B = fail(sk), fail(se); fa, fb = A[1] or bool(A[2]), B[1] or bool(B[2])
        pub = row.audit_state.startswith("not_free"); tot += 1; agree += (fa == pub) if row.not_audited == 0 else 0
        if fa != fb: moved[k] += int(row.not_free_fail)
        if k == "H" or fa != fb: out[f"{k} {row.date}"] = dict(published=row.audit_state, share=A[0], fail=fa, setups=A[2], share_excl_self=B[0], fail_excl_self=fb, setups_excl_self=B[2], empty=int(row["empty"]))
res = dict(note="Live (paper, run 1). Exploratory, 1 configuration. SEAT-MIN from session 12-23 only. Educational only - not financial advice.", seat_days_that_would_have_passed=dict(moved), detail=out)
json.dump(res, open(HERE + "/selfcap.json", "w"), indent=1); print(json.dumps(res, indent=1)); print(agree, tot, L.audit_state.unique())
