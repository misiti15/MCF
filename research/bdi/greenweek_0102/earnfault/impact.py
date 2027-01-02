"""GW18 impact: Live lots (all accounts, closed, R after LR8 costs) on symbols with earnings near the session.
Calendars (labelled): NASDAQ = union of the live earnings/<d>.json files 11-20..12-17 on mcf-data (true Nasdaq calendar,
report dates only, covers report dates through 12-23); NEWS = Alpaca news release headlines (news_scan.py).
Usage: python impact.py LOTS.parquet EARN_DIR NEWS.jsonl OUT_DIR REPO. Educational only - not financial advice."""
import sys, json, glob, re
import pandas as pd
LOTS, ED, NEWS, OUT, ROOT = sys.argv[1:6]
sys.path.insert(0, ROOT)
from mcf.analytics import robust
t = pd.read_parquet(LOTS)
t["date"] = pd.to_datetime(t["date"])
sess = sorted(t["date"].unique())
prev = {d: sess[i - 1] for i, d in enumerate(sess) if i}
# NASDAQ calendar (nasdaq-sourced files only)
nas = {}
for f in sorted(glob.glob(f"{ED}/*.json")):
    r = json.load(open(f))
    if r["source"] != "nasdaq":
        continue
    for s, ds in r["symbols"].items():
        nas.setdefault(s, set()).update(pd.Timestamp(x) for x in ds)
NAS_MAX = pd.Timestamp("2026-12-23")
# fallback (what live actually excluded 12-18..) per day
fb = {pd.Timestamp(json.load(open(f))["day"]): set(json.load(open(f))["symbols"]) for f in glob.glob(f"{ED}/*.json")}
# NEWS release headlines: quarterly/fiscal results only
Q = re.compile(r"\b(quarter|Q[1-4]|fiscal|financial results|earnings|half[- ]year|first[- ]half|nine[- ]month)\b", re.I)
BAD = re.compile(r"\b(release date|to report|will report|schedul|conference call|dividend|deliver(y|ies)|trial|phase|drilling|preliminary)\b", re.I)
news = []
for l in open(NEWS):
    x = json.loads(l)
    if x["release"] and Q.search(x["headline"]) and not BAD.search(x["headline"]) and len(x["symbols"] or []) <= 2:
        ts = pd.Timestamp(x["created"]).tz_convert("America/New_York").tz_localize(None)
        for s in x["symbols"]:
            news.append((s, ts))
nw = pd.DataFrame(news, columns=["symbol", "ts"])
def news_reaction(sym, d):
    """release published after the prior session's 15:55 ET and before 09:35 ET of session d."""
    p = prev.get(d)
    if p is None: return False
    x = nw[nw.symbol == sym]
    return bool(((x.ts > p + pd.Timedelta(hours=15, minutes=55)) & (x.ts <= d + pd.Timedelta(hours=9, minutes=35))).any())
def nas_flags(sym, d):
    ds = nas.get(sym, set())
    p = prev.get(d)
    e0 = any(x == d or (p is not None and x == p) for x in ds)   # report day or the prior session (time unknown)
    lo, hi = d - pd.offsets.BDay(4), d + pd.offsets.BDay(4)
    b4 = any(lo <= x <= hi for x in ds)
    return e0, b4
rows = []
for k, g in t.groupby(["symbol", "date"]):
    e0, b4 = nas_flags(*k)
    rows.append(dict(symbol=k[0], date=k[1], nas_e0=e0, nas_b4=b4, news_e0=news_reaction(*k), fb_excl=k[0] in fb.get(k[1], set())))
f = pd.DataFrame(rows)
t = t.merge(f, on=["symbol", "date"])
t["period"] = (t.date >= "2026-12-18").map({True: "FAULT 12-18..12-31", False: "CONTROL 12-02..12-17"})
t["any_e0"] = t.nas_e0 | t.news_e0
def stats(x):
    if not len(x): return dict(lots=0)
    dd = robust.by_day([[d.strftime("%Y-%m-%d"), len(g), g.net.sum()] for d, g in x.groupby("date")])
    best = max(dd.items(), key=lambda kv: kv[1][1]) if dd else None
    n, tot = len(x), x.net.sum()
    rb = dict(avgR_wo_best_day=round((tot - best[1][1]) / (n - best[1][0]), 3) if best and n > best[1][0] else None,
              best_day_share=round(best[1][1] / tot, 2) if best and tot > 0 else None,
              day_t=round(robust.day_t_daily(dd) or 0, 2), avgR_wo_top2=(lambda v: round(v, 3) if v is not None else None)(robust.wo_top_days(dd, 2)))
    return dict(lots=len(x), symdays=x.groupby(["symbol", "date"]).ngroups, net_R=round(x.net.sum(), 2),
                avgR=round(x.net.mean(), 3), gross_R=round(x.gross.sum(), 2), days=x.date.nunique(),
                primary_lots=int((x.account == "primary").sum()), primary_net=round(x[x.account == "primary"].net.sum(), 2),
                graveyard_lots=int((x.account == "graveyard").sum()), **rb)
res = {}
for per, g in t.groupby("period"):
    res[per] = {"all_lots": dict(lots=len(g), net_R=round(g.net.sum(), 1), avgR=round(g.net.mean(), 3))}
    for fl in ["nas_e0", "nas_b4", "news_e0", "any_e0"]:
        res[per][fl] = stats(g[g[fl]])
    res[per]["fallback_listed_but_traded"] = int(g.fb_excl.sum())
json.dump(res, open(f"{OUT}/impact.json", "w"), indent=1, default=str)
cols = ["period", "date", "account", "strategy", "symbol", "side", "entry_time", "gross", "net", "nas_e0", "nas_b4", "news_e0"]
t[t.nas_b4 | t.news_e0][cols].sort_values(["date", "symbol"]).to_csv(f"{OUT}/flagged_lots.csv", index=False)
print(json.dumps(res, indent=1, default=str))
