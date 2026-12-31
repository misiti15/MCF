"""REPS-RWR4-1231 (consultant daily check-in 2026-12-31; research only, no live change, 1 configuration).
Educational only - not financial advice.
Question: NM-RWR4-ns2-up3-qqqup-slopedn-short (Testing E) is the closest non-member to C3-BAR2 on quality but short
of reps (46 lots / 13 days). Is it QUIET (no signals) or BLOCKED (signals skipped), and by what?
Live lots: run 1, LR8 R after costs. Skips: the journals' skipped-signal log (counts only, no what-if R used).
Usage (from a checkout with the mcf-data* refs fetched): python reps_rwr4.py <code_dir>"""
import sys, pandas as pd
sys.path.insert(0, sys.argv[1])
from mcf.report import c20 as C20
j = C20.read_journals("origin", since="2026-12-02")
t, sg = j["trades"], j["skipped"]
K = sys.argv[2] if len(sys.argv) > 2 else "NM-RWR4-ns2-up3-qqqup-slopedn-short"
x = t[(t.strategy == K) & (t.account != "graveyard")]
print("lots since 12-02:", len(x), round(x.r.sum(), 2)); print(x.groupby(["date", "account"]).r.agg(["size", "sum"]).round(2).to_string())
s = sg[(sg.strategy == K) & (sg.account != "graveyard")].copy()
print("skips since 12-02:", len(s), "days", s.day.nunique())
s["why"] = s.reason.astype(str).str.replace(r"[-+]?\d[\d.,]*%?", "#", regex=True).str[:48]
print(s.groupby("why").size().sort_values(ascending=False).head(12).to_string())
print(s.groupby("day").size().to_string())
s["first"] = ~s.sort_values("ts").duplicated(["day", "symbol"])
print("distinct name-days skipped:", int(s["first"].sum()))
print(s[s["first"]].groupby("why").size().sort_values(ascending=False).head(8).to_string())
