"""A18 scout: list every poll gap and tag hand-overs (Live poll logs + GitHub job records). Not the census: no signals, no R.
usage: python gap_table.py <polls.csv.gz> <trade_jobs.csv> <out gaps.csv> [min_gap_s=150]. Educational only - not financial advice."""
import sys
import numpy as np, pandas as pd
P = pd.read_csv(sys.argv[1]); J = pd.read_csv(sys.argv[2]); OUT = sys.argv[3]; MIN = float(sys.argv[4]) if len(sys.argv) > 4 else 150
J = J[J.trade_concl == "success"]
hms = lambda s: f"{int(s)//3600:02d}:{int(s)%3600//60:02d}:{int(s)%60:02d}"
sec = lambda x: int(x[11:13]) * 3600 + int(x[14:16]) * 60 + int(x[17:19])
rows = []
for (a, d), x in P.groupby(["account", "day"]):
    x = x.sort_values(["s", "k"]); j = J[(J.account == a) & (J.day == d)].sort_values("trade_start")
    ends = [sec(v) for v in j.trade_end]; starts = [sec(v) for v in j.trade_start]
    s = x.s.values; lms = x.lms.values; ms = x.ms.values
    for i in range(1, len(s)):
        g = s[i] - s[i - 1]
        restart = lms[i] == 0                      # first record of a new runner process (its logging timer starts at 0)
        if g < MIN and not restart:
            continue
        je = [e for e in ends if s[i - 1] <= e <= s[i] + 5]; js = [b for b in starts if s[i - 1] <= b <= s[i] + 5]
        rows.append(dict(account=a, day=d, last_poll=hms(s[i - 1]), next_poll=hms(s[i]), gap_s=int(g),
                         kind="handover" if restart else "in-job", prev_job_trade_end=hms(je[0]) if je else "",
                         next_job_trade_start=hms(js[0]) if js else "", next_poll_fetch_ms=int(ms[i]),
                         last_lm=x.lm.values[i - 1], next_lm=x.lm.values[i]))
G = pd.DataFrame(rows); G.to_csv(OUT, index=False)
H = G[G.kind == "handover"]; I = G[G.kind == "in-job"]
print("hand-overs", len(H), "gap s p50/p90/max", H.gap_s.quantile([.5, .9, 1]).round().tolist())
print(H.groupby("account").gap_s.agg(["size", "median", "max"]).to_string())
print("in-job gaps >=", MIN, "s:", len(I)); print(I.groupby("account").gap_s.agg(["size", "median", "max"]).to_string())
print(I.sort_values("gap_s", ascending=False).head(12).to_string())
