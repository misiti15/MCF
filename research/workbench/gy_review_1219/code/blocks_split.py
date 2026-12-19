"""GY-REVIEW 1219: split.json for the engine parents (blocks_live.json = live Graveyard YAML blocks, config as of trunk
2026-12-19): live traded sessions in ALL accounts (run kind paper, identical signals once) to 2026-12-18 (engine disk
extended to 12-18 from the session packs + a GET-only Alpaca fill of 12-15); FIT = first ceil(D/2) sessions (choice
only), CHECK = later sessions. Usage: python blocks_split.py OUTDIR(lots.parquet) WBT. Educational only - not financial advice."""
import json, math, sys
import pandas as pd
G, WBT = sys.argv[1], sys.argv[2]
ROLE = {"NS5-sma50-flush-oversold-long": "promise",
        "CWT13-vwapstretch-z075-short": "promise",
        "NM-RWR1-exh150-gapdn-spyup-pm-short": "promise",
        "GEN-261027-09-ORBfailDn-Gapge2-Slope6ge0p03-LAM-BRvwlt0p5-t05s05-short": "archive",
        "GEN-261023-05-NewLOD-SMA20dlem0p94-ORLdistlem0p24-PM-BRopgt0p65-hold-long": "archive",
        "GEN-261023-03-RSI5le13-VWAPatrlem0p34-OPEN-BRvwgt0p6-holdtr-short": "archive",
        "GEN-261026-06-NewLOD-SMA20slopelem0p28-LATE-SPYltm0p25-t1s1-long": "archive-parent-only",
        "GEN-261019-07-VolRatioge2-UpWickge0p59-DayRngVsPrevge1p5-LATE-SPYgt0p5-t05s1-long": "archive-parent-only",
        "GEN-261023-04-EMAdChglem0p028-PDHdistle0p074-EMAdifflem0p46-PM-QQQltm0p6-t1s1-long": "archive-parent-only",
        "GEN-261021-02-BarRngATRge0p14-PDLdistlem0p045-OPEN-SPYgt0p5-t1s1-long": "promise-parent-only",
        "GEN-261019-06-VWAPxUp-EMAdiffge0p29-PM-SPYgt0p5-holdtr-long": "promise-parent-only"}
t = pd.read_parquet(f"{G}/lots.parquet").rename(columns={"strategy": "setup"})
t = t.drop_duplicates(["setup", "symbol", "date", "entry_et"])
def st(x):
    if not len(x): return dict(n=0)
    d = x.groupby("date").r.sum(); b = d.idxmax(); rest = x[x.date != b]
    return dict(n=int(len(x)), avg=round(x.r.mean(), 3), wo=round(rest.r.mean(), 3) if len(rest) else None, worst=round(d.min(), 2), total=round(x.r.sum(), 1))
out = {}
for p, role in ROLE.items():
    x = t[(t.setup == p) & (t.date <= "2026-12-18")]
    days = sorted(x.date.unique()); D = len(days); k = math.ceil(D / 2)
    a = st(x)
    out[p] = dict(first=days[0], fit_last=days[k - 1], D=D, fit_days=days[:k], check_days=days[k:], live_all=a,
                  live_fit=st(x[x.date <= days[k - 1]]), live_check=st(x[x.date > days[k - 1]]),
                  proven=bool(a["avg"] > 0 and (a["wo"] or -1) > 0), comeback=True, role=role)
    print(p[:40], role, D, days[0], days[k - 1], a, out[p]["live_check"])
json.dump(out, open(f"{WBT}/split.json", "w"), indent=1)
