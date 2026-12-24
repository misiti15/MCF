# Direct check: account-days 12-01..12-04 at any seat count, plus F before/after its own cut. Educational only - not financial advice.
import gzip, json
from pathlib import Path
import numpy as np, pandas as pd
S = Path("/tmp/claude-0/-home-user-MCF/ef11b339-2159-527b-8efb-f9a55db8e490/scratchpad"); H = Path(__file__).parent
sec = lambda h: int(h[:2])*3600 + int(h[3:5])*60 + int(h[6:8])
q = pd.read_csv(S/"rb/research/accel_1222/r3/pollcost/out/acct_day.csv"); q = q[q.dec == 1]
out = {}
for L, k in dict(H="primary", G="testing", A="testing2", B="explore1", C="livelab", D="testingd", E="testinge", F="testingf").items():
    for d in ("2026-12-01", "2026-12-02", "2026-12-03", "2026-12-04"):
        r = sorted({(j["t"], int(j["lm"][-2:]) % 5 == 4, j["lms"] == 0) for f in (S/"data/tree"/k/"polls"/d).glob("*.gz") for j in map(json.loads, gzip.open(f, "rt"))})
        D = [sec(n[0]) - sec(p[0])//60*60 - 63 for p, n in zip(r, r[1:]) if p[1] and not n[2] and p[0] >= "09:35:00" and n[0] <= "15:50:00"]
        N = q[(q.account == k) & (q.day == d)].N
        out[f"{L} {d}"] = dict(N=int(N.iloc[0]) if len(N) else None, polls=len(D), median=float(np.median(D)) if D else None, late=int(sum(x > 200 for x in D)))
e = q[(q.day < "2026-12-02")]; F = e[e.account == "testingf"][["day", "N", "D", "Wk"]].round(1).values.tolist(); hh = e[e.account == "primary"][["day", "N", "D", "Wk"]].round(1).values.tolist()
R = json.loads((H/"results.json").read_text()); R["direct_12-01_to_12-04"] = out; R["testing_F_before_ARENA_[day,seats,mean_busy_s,watchlist_k]"] = F
R["thin_name_note"] = "Rescue rate 1 minute after a decision when that minute was polled 7 of 465 (1.5%); when it was skipped, orders 2-4 minutes after the decision make 86 in about 6,174 (1.4%). No visible net loss; exploratory."
R["corrections"] = ["Runner sleeps 63 s minus the START second of the poll, counted from the poll's end. It does not wake at :03 of the next minute; decision polls start at a median :16. Busy-time formula is unaffected.",
 "Testing B's miss rests on one day: without 12-17 it is 0.978% late (passes); without 12-17 and 12-24 1.022% (just misses).",
 "'Late' is busy time from poll start. Counted from the decision bar close, 2.57% of decision polls end after 200 s (A 10.6%, B 8.8%, E 1.01%)."]
R["configs_scored"]["extra"] = 10; R["configs_scored"]["total"] = 12; R["configs_scored"]["list"].append("12-01..12-04 direct late share")
(H/"results.json").write_text(json.dumps(R, indent=1, default=str)); print(json.dumps(out)); print(F); print(hh[-12:])
