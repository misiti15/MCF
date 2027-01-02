"""GW12 Leg A: re-walk Live ARENA entries on 1-minute SIP bars at stop multipliers m (risk-constant: shares / m), LR8 costs.
Usage: python rewalk.py ROOT LOTS.parquet BLOCKS.json M1DIR OUT.parquet MODE [MULTS]
MODE = parity0 | parity1 (entry minute = fill minute / fill minute + 1) ; MULTS e.g. 1.0,1.25,1.5 (default 1.0).
Educational only - not financial advice."""
import json, re, sys
from pathlib import Path
import numpy as np, pandas as pd
ROOT, LOTS, BLK, M1, OUT, MODE = sys.argv[1:7]
MULTS = [float(x) for x in (sys.argv[7] if len(sys.argv) > 7 else "1.0").split(",")]
sys.path.insert(0, ROOT); sys.path.insert(0, str(Path(__file__).parent))
from mcf.config import load_config
from mcf.costs import lot_costs, live_model
from walk_ss import walk

LOCK = ("2024-11-01", "2025-02-28")
model = live_model(load_config())
t = pd.read_parquet(LOTS)
assert not t.date.between(*LOCK).any()
blocks = json.load(open(BLK))
ny = lambda s: pd.to_datetime(s, utc=True).dt.tz_convert("America/New_York")
t["et"] = ny(t.entry_time); t["xt_live"] = ny(t.exit_time)
hm = lambda x: (x.dt.hour * 100 + x.dt.minute).astype(int)
t["tod"] = hm(t.et)
if MODE == "parity1":
    t["tod"] = hm(t.et + pd.Timedelta(minutes=1))
lx = hm(t.xt_live)
t["xend"] = np.where((t.exit_reason == "flatten") & (lx < 1550), lx, 1555)


def mgmt(r):
    b = blocks.get(f"{r.strategy}|{r.account}") or {}
    tr = None
    if b.get("trail_r") is not None:
        tr = (float(b.get("trail_after_r") or 1.0), float(b["trail_r"]))
    elif b.get("geom") == "holdtr" or re.search(r"-holdtr-(long|short)", r.strategy):
        tr = (1.0, 1.0)
    ts = b.get("time_stop_min")
    return (tr[0] if tr else np.nan, tr[1] if tr else np.nan, float(ts) if ts else np.nan,
            float(b.get("time_stop_min_r") or 99), float(b.get("spy_exit_pct") or 0) or np.nan)


M = np.array([mgmt(r) for r in t.itertuples()], float)
t["trail_trig"], t["trail_dist"], t["tstop"], t["tstop_r"], t["spy_exit"] = M.T
t["risk1"] = (t.entry - t.stop).abs()
t = t[(t.risk1 > 0) & (t.shares > 0)].copy()
t["risk_usd"] = t.risk1 * t.shares

# SPY minute closes for SPY exits
spyb = pd.read_parquet(Path(M1) / "SPY.parquet")
SPY = {(d, h * 60 + m): c for d, h, m, c in zip(spyb.index.date.astype(str), spyb.index.hour, spyb.index.minute, spyb.close)}

rows = []
for m in MULTS:
    T = t.copy()
    T["stop"] = T.entry - T.side * m * T.risk1
    T["tgt"] = np.where(T.target.notna(), T.entry + T.side * m * (T.target - T.entry).abs(), np.nan)
    PX = np.full(len(T), np.nan); KD = np.full(len(T), -1); XT = np.full(len(T), -1)
    pos = {ix: i for i, ix in enumerate(T.index)}
    for sym, g in T.groupby("symbol"):
        p = Path(M1) / f"{sym}.parquet"
        if not p.exists():
            continue
        b = pd.read_parquet(p)
        px, kd, xt = walk(g, b, SPY if g.spy_exit.notna().any() else None)
        ii = [pos[i] for i in g.index]
        PX[ii], KD[ii], XT[ii] = px, kd, xt
    T["px"], T["kind"], T["xt"] = PX, KD, XT
    T["m"] = m
    q = T.shares / m
    T["gross_m"] = T.side * (T.px - T.entry) * q / T.risk_usd
    why = np.where(T.kind == 1, "stop", np.where(T.kind == 2, "target", "flatten"))
    cost = [lot_costs(int(s), float(e), float(qq), [(float(qq), float(x), w)], None if tg != tg else float(tg), d, model)["total"]
            if x == x else np.nan for s, e, qq, x, w, tg, d in zip(T.side, T.entry, q, T.px, why, T.tgt, T.date)]
    T["cost_r_m"] = np.array(cost) / T.risk_usd
    T["net_m"] = T.gross_m - T.cost_r_m
    rows.append(T[["k", "strategy", "account", "symbol", "date", "side", "tod", "entry", "shares", "risk_usd", "exit_reason",
                   "gross", "net", "m", "px", "kind", "xt", "gross_m", "cost_r_m", "net_m", "spread_bps"]])
    print(m, "walked", int(np.isfinite(PX).sum()), "of", len(T), "avg net", round(float(np.nanmean(T.net_m)), 4), flush=True)
pd.concat(rows).to_parquet(OUT)
