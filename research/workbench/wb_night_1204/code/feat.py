"""FIT-half live trades of a parent joined to the raw-hit gate features (same bar), losers vs winners per feature.
Usage (cwd wbt/root): python feat.py PARENT_PREFIX [copy_spec_json] [--all]. Educational only."""
import json, sys, glob
import numpy as np, pandas as pd
WBT = "/tmp/claude-0/s/804116598332/scratchpad/wbt"
sys.path.insert(0, WBT + "/code")
pre = sys.argv[1]; spec = json.loads(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].startswith("{") else {}
ALL = "--all" in sys.argv
t = pd.read_pickle("/tmp/claude-0/s/804116598332/scratchpad/n1204/tx1204.pkl")
split = json.load(open("/tmp/claude-0/s/804116598332/scratchpad/n1204/sp/split.json"))
g = t[t.setup.str.startswith(pre)].copy(); p = g.setup.value_counts().index[0]; g = g[g.setup == p]
fl = split[p]["fit_last"]
if not ALL:
    g = g[(g.date <= fl) | (g.date == "2026-12-04")]
et = pd.to_datetime(g.entry_time, utc=True).dt.tz_convert("America/New_York")
m = et.dt.hour * 60 + et.dt.minute
g["tod5"] = ((m // 5) * 5).map(lambda x: (x // 60) * 100 + x % 60)
SPD = "/tmp/claude-0/s/804116598332/scratchpad/n1204/sp"
fs = sorted(f for d in ("raw", "rawnew", "raw_gy") for f in glob.glob(f"{SPD}/{d}/raw_2026-1*.parquet"))
H = pd.concat([pd.read_parquet(f) for f in fs]); H["setup"] = H.setup.astype(str); H = H[H.setup == p]
# a live entry at minute m comes from the 5-min bar closing at or just before m
H = H.sort_values("tod")
rows = []
for i, r in g.iterrows():
    h = H[(H.symbol == r.symbol) & (H.date == r.date) & (H.tod <= r.tod5 + 5)]
    rows.append(h.iloc[-1] if len(h) else None)
ok = [x is not None for x in rows]
F = pd.DataFrame([x for x in rows if x is not None]).reset_index(drop=True)
G = g[ok].reset_index(drop=True)
F["r"] = G.r.values; F["date"] = G.date.values; F["mfe"] = G.mfe_r.values; F["mae"] = G.mae_r.values; F["xr"] = G.exit_reason.astype(str).values
F["dow"] = pd.to_datetime(F.date).dt.dayofweek
import evalx as E
E.set_ctx950()
F["spy_since950"] = F.spy_fo - F.date.map(E.SPY950); F["qqq_since950"] = F.qqq_fo - F.date.map(E.QQQ950)
if spec.get("gates"):
    F = F[E.gate_mask(F, spec["gates"])]
if spec.get("window"):
    F = F[(F.tod >= spec["window"][0]) & (F.tod <= spec["window"][1])]
print(p, "fit_last", fl, "live trades", len(g), "matched", len(F), "avg", round(F.r.mean(), 3), "days", F.date.nunique())
W, L = F[F.r > 0], F[F.r <= 0]
num = [c for c in F.columns if c not in ("setup", "symbol", "date", "r", "xr", "side", "entry", "stop", "tgt") and F[c].dtype.kind in "fiub"]
out = []
for c in num:
    a, b = W[c].astype(float), L[c].astype(float)
    if a.notna().sum() < 4 or b.notna().sum() < 4: continue
    iqr = (F[c].quantile(.75) - F[c].quantile(.25)) or F[c].std() or 1
    q = pd.qcut(F[c].rank(method="first"), 3, labels=False)
    tr = F.groupby(q).r.mean().round(3).tolist()
    out.append((c, round(a.median(), 3), round(b.median(), 3), round((a.median() - b.median()) / iqr, 2), tr))
out.sort(key=lambda x: -abs(x[3]))
for o in out[:22]: print(o)
print("by exit", F.groupby("xr").r.agg(["size", "mean"]).round(3).to_dict())
print("mfe of losers q", F[F.r <= 0].mfe.quantile([.25, .5, .75]).round(2).tolist(), "winners", F[F.r > 0].mfe.quantile([.25, .5, .75]).round(2).tolist())
