"""GY-REVIEW 1212: blocks_live.json (live Graveyard YAML blocks) + split.json for the engine parents: live traded sessions
in ALL accounts (run kind paper, identical signals once) to 2026-12-11 (engine disk extended to 12-11 from the session
packs); FIT = first ceil(D/2) sessions (choice only), CHECK = later sessions. Educational only - not financial advice."""
import json, math, sys
import pandas as pd, yaml
LIVE, G = sys.argv[1], sys.argv[2]  # argv[3] = gy_review_2026-12-12.csv (diagnosis-only setups get a split too)
ROLE = {"GEN-261019-03-Ret15mATRlem0p12-FromOpenATRlem0p34-SMA20slopege0p29-PM-BRoplt0p5-t05s1-long": "promise",
        "NM-ETF-late-dip-di-long-WB4": "promise",
        "GEN-261027-02-NewLOD-RSI14le35-Gapge2-PM-SPYup-holdtr-long": "archive",
        "L3-gap-slope-fromopen-FD-WB4": "archive-parent-only",
        "MF4-h40-open-flowsell": "archive-parent-only",
        "GEN-261029-03-MACDhlem0p12-Ret5mlem0p062-Gapge2-PM-QQQup-hold-long": "archive-parent-only"}
cls = pd.read_csv(sys.argv[3])
for s in cls[cls.cls.isin(["Promise", "Archive candidate"])].setup:
    ROLE.setdefault(s, "diag-only")
cfg = yaml.safe_load(open(f"{LIVE}/config/account_graveyard.yaml"))["strategies"]
json.dump({s: {"account": "graveyard", "block": cfg[s]} for s in ROLE if not ROLE[s].startswith("diag")}, open(f"{G}/wbt/blocks_live.json", "w"), indent=1, default=str)
t = pd.read_parquet(f"{G}/lots.parquet").rename(columns={"strategy": "setup"})
t = t.drop_duplicates(["setup", "symbol", "date", "entry_et"])
def st(x):
    if not len(x): return dict(n=0)
    d = x.groupby("date").r.sum(); b = d.idxmax(); rest = x[x.date != b]
    return dict(n=int(len(x)), avg=round(x.r.mean(), 3), wo=round(rest.r.mean(), 3) if len(rest) else None, worst=round(d.min(), 2), total=round(x.r.sum(), 1))
out = {}
for p, role in ROLE.items():
    x = t[(t.setup == p) & (t.date <= "2026-12-11")]
    days = sorted(x.date.unique()); D = len(days); k = math.ceil(D / 2)
    a = st(x)
    out[p] = dict(first=days[0], fit_last=days[k - 1], D=D, fit_days=days[:k], check_days=days[k:], live_all=a,
                  live_fit=st(x[x.date <= days[k - 1]]), live_check=st(x[x.date > days[k - 1]]),
                  proven=bool(a["avg"] > 0 and (a["wo"] or -1) > 0), comeback=True, role=role)
    print(p[:40], role, D, days[0], days[k - 1], a, out[p]["live_check"])
json.dump(out, open(f"{G}/wbt/split.json", "w"), indent=1)
