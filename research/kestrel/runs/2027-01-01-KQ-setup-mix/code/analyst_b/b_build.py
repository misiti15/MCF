"""Educational only - not financial advice.

KQ-16 analyst B, step 1: independent rebuild of the Live lot table from the raw journals.
Own SQL, own time conversion, own duplicate rule, own tags, own SPY tide tag, own beta fit and market return.
The one shared piece is mcf.costs.cost_r_lr8 (it IS the cost basis) and the ETF leverage map (a definition).
Prints counts only: no average R of any bucket, setup or cell.

Run with cwd = code-branch checkout:
  PYTHONPATH=$S/pylib python3 b_build.py <dbdir> <packdir> <spy_1min.parquet> <outdir>
"""
import json, sqlite3, sys, os, glob
import numpy as np, pandas as pd

DB, PACKS, SPYF, OUT = sys.argv[1:5]
sys.path.insert(0, os.getcwd())
from mcf.costs import cost_r_lr8
from mcf.config import load_config
from mcf.analytics.madj import ETF_BETA

ORDER = [("primary", "journal.db"), ("testing", "mcf-data-testing.db"), ("testing2", "mcf-data-testing2.db"),
         ("gen", "mcf-data-gen.db"), ("graveyard", "mcf-data-graveyard.db"), ("livelab", "mcf-data-livelab.db"),
         ("explore1", "mcf-data-explore1.db"), ("testingd", "mcf-data-testingd.db"),
         ("testinge", "mcf-data-testinge.db"), ("testingf", "mcf-data-testingf.db")]
HALF = {"2026-11-27", "2026-12-24"}
C1_BP = (0.8487, 1.6256)
C3_BP = (0.04782, 0.09724)
CORE = ["L3-gap-slope-fromopen-FD", "RW3-gapdn-rsi5pop-flowsell-short-FD",
        "RW5-heat30-flowsell-rsi5pop-gapdn-short-FD"]
log = []


def say(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    log.append(s)


def et(col):
    return pd.to_datetime(col, utc=True, format="mixed").dt.tz_convert("America/New_York")


def meta_json(m):
    m = m or ""
    j = m.rfind("}")
    if j < 0 or not m.lstrip().startswith("{"):
        return {}
    try:
        return json.loads(m[: j + 1])
    except ValueError:
        return {}


# ---------------------------------------------------------------- journals
live, wi = [], []
for k, (acct, f) in enumerate(ORDER):
    con = sqlite3.connect(os.path.join(DB, f))
    kinds = dict(con.execute("select kind, id from runs").fetchall())
    a = pd.read_sql_query("select * from trades where run_id = ? and exit_time is not null and exit is not null",
                          con, params=(kinds["paper"],))
    a["acct"], a["ord"] = acct, k
    live.append(a)
    w = pd.read_sql_query("select * from trades where run_id = ? and meta like '%why=spread is %of stop distance%'",
                          con, params=(kinds["whatif"],))
    w["acct"], w["ord"] = acct, k
    wi.append(w)
    con.close()
L = pd.concat(live, ignore_index=True)
say("raw closed Live lots", len(L))
L["t_in"], L["t_out"] = et(L["entry_time"]), et(L["exit_time"])
L["jdate"] = L["date"].astype(str).str[:10]
L["date_et"] = L["t_in"].dt.strftime("%Y-%m-%d")
say("journal date != ET entry date:", int((L.jdate != L.date_et).sum()))
L["hm"] = L.t_in.dt.hour * 60 + L.t_in.dt.minute
L["key"] = L.strategy + "|" + L.symbol + "|" + L.date_et + "|" + L.t_in.dt.strftime("%H:%M")
L = L.sort_values(["ord", "id"]).reset_index(drop=True)
L["dup"] = L.duplicated("key", keep="first")
say("duplicates", int(L.dup.sum()), "by acct", L[L.dup].acct.value_counts().to_dict())

cfg = {"costs": load_config().get("costs") or {}}
L["r"] = cost_r_lr8(L, cfg).astype(float)
risk = (L.entry - L.stop).abs() * L.shares.abs()
L["r_gross"] = np.where(risk > 0, L.pnl / risk, L.r_multiple)
say("non-finite r", int((~np.isfinite(L.r)).sum()), "non-finite r_gross", int((~np.isfinite(L.r_gross)).sum()))
L = L[~L.dup].copy()
L["date"] = L.date_et
say("lots counted once", len(L), "setups", L.strategy.nunique(), "sessions", L.date.nunique(),
    L.date.min(), L.date.max())
assert L.date.min() >= "2026-10-06"

L["graveyard"] = (L.acct == "graveyard").astype(int)
L["arena_era"] = (L.date >= "2026-12-02").astype(int)
L["tb3"] = np.where(L.hm < 630, "0950-1029", np.where(L.hm < 750, "1030-1229", "1230-close"))
L["side_lbl"] = np.where(L.side < 0, "short", "long")
L["stop_pct"] = (L.entry - L.stop).abs() / L.entry * 100
mj = L.meta.map(meta_json)
bid = pd.to_numeric(mj.map(lambda d: d.get("bid")), errors="coerce")
ask = pd.to_numeric(mj.map(lambda d: d.get("ask")), errors="coerce")
L["spread_frac"] = (ask - bid) / (L.entry - L.stop).abs()
say("lots with a quote", int(L.spread_frac.notna().sum()), "entries before 09:50", int((L.hm < 590).sum()))
say("arena", int((L.graveyard == 0).sum()), "before", int(((L.graveyard == 0) & (L.arena_era == 0)).sum()),
    "since", int(((L.graveyard == 0) & (L.arena_era == 1)).sum()),
    "since to 12-24", int(((L.graveyard == 0) & (L.arena_era == 1) & (L.date <= "2026-12-24")).sum()),
    "graveyard", int(L.graveyard.sum()))

# ---------------------------------------------------------------- own breakpoints (no R)
pub = (L.date <= "2026-11-19") & (L.graveyard == 0)
p1 = L[pub & (L.side_lbl == "short")].stop_pct
p3 = L[pub & L.spread_frac.notna()].spread_frac
q1 = p1.quantile([1 / 3, 2 / 3]).tolist()
q3 = p3.quantile([1 / 3, 2 / 3]).tolist()
# the frozen values are printed to 4 decimals (C1, percent) and 5 decimals (C3): compare at that rounding
say("C1 own breakpoints", q1, "lots", len(p1), "equal frozen:", [round(a, 4) == b for a, b in zip(q1, C1_BP)])
say("C3 own breakpoints", q3, "lots", len(p3), "equal frozen:", [round(a, 5) == b for a, b in zip(q3, C3_BP)])
L["c1_third"] = np.where(L.stop_pct <= C1_BP[0], "tight", np.where(L.stop_pct > C1_BP[1], "wide", "mid"))
L["c3_third"] = np.where(L.spread_frac.isna(), "", np.where(L.spread_frac <= C3_BP[0], "low",
                         np.where(L.spread_frac > C3_BP[1], "high", "mid")))
L["c2_core"] = L.strategy.isin(CORE).astype(int)
L["before13"] = (L.hm < 780).astype(int)
cc = L[(L.acct == "primary") & (L.c2_core == 1) & (L.date <= "2026-11-19")]
say("T7 core lots", len(cc), "before 13:00", int(cc.before13.sum()))

# ---------------------------------------------------------------- SPY: tide tag and entry->exit return
spy = pd.read_parquet(SPYF)
spy = spy[spy.symbol == "SPY"].sort_values("ts").reset_index(drop=True)
spy["tet"] = spy.ts.dt.tz_convert("America/New_York")
spy["d"] = spy.tet.dt.strftime("%Y-%m-%d")
spy["m"] = spy.tet.dt.hour * 60 + spy.tet.dt.minute
rows = []
for d, g in spy.groupby("d"):
    a = g[g.m <= 589].close.iloc[-1]                       # 09:49 bar close = the 09:50 state
    endm = 779 if d in HALF else 959                       # last bar before the calendar close
    b = g[g.m <= endm].close.iloc[-1]
    pct = (b / a - 1) * 100
    rows.append((d, len(g), a, b, pct, "up" if pct > 0.25 else "down" if pct < -0.25 else "flat"))
days = pd.DataFrame(rows, columns=["date", "bars", "spy_0949", "spy_close", "pct", "tide3"])
L = L.merge(days[["date", "tide3"]], on="date", how="left")
say("tide sessions", days.tide3.value_counts().to_dict(), "lots without a tide tag", int(L.tide3.isna().sum()))
L["c4_tide"] = np.where(L.tide3 == "flat", "flat",
                        np.where(((L.tide3 == "up") & (L.side > 0)) | ((L.tide3 == "down") & (L.side < 0)),
                                 "with", "against"))

sidx = pd.DatetimeIndex(spy.ts)
sclose = spy.close.to_numpy()
sdate = spy.d.to_numpy()


def spy_px(t):
    tt = t.dt.tz_convert("UTC").dt.floor("1min")
    i = sidx.searchsorted(pd.DatetimeIndex(tt), side="right") - 1
    ok = i >= 0
    px = np.where(ok, sclose[np.clip(i, 0, None)], np.nan)
    same = np.where(ok, sdate[np.clip(i, 0, None)] == t.dt.strftime("%Y-%m-%d").to_numpy(), False)
    return np.where(same, px, np.nan)


L["spy_ret"] = spy_px(L.t_out) / spy_px(L.t_in) - 1
say("lots without a SPY return", int(L.spy_ret.isna().sum()))

# ---------------------------------------------------------------- own beta: prior <= 10 sessions, 5-minute log returns
need = set(L.symbol.unique())
stats = {}
packs = sorted(glob.glob(os.path.join(PACKS, "1min-2026-*.parquet")))
for f in packs:
    d = os.path.basename(f)[5:15]
    p = pd.read_parquet(f, columns=["symbol", "ts", "close"])
    p["symbol"] = p.symbol.astype(str)
    sp = spy[spy.d == d]                                      # full-session SPY (covers the short packs)
    p = p[p.symbol.isin(need) & (p.symbol != "SPY")]
    tet = p.ts.dt.tz_convert("America/New_York")
    p["m"] = tet.dt.hour * 60 + tet.dt.minute
    p = p[(p.m >= 570) & (p.m < 960)]
    w = p.pivot_table(index="m", columns="symbol", values="close", aggfunc="last")
    last_m = int(p.m.max()) if len(p) else 569
    grid = np.arange(570, 960)
    w = w.reindex(grid).ffill()
    w.loc[w.index > last_m] = np.nan                          # no stock bars after a short pack ends
    m = sp.set_index("m").close.reindex(grid).ffill()
    take = grid[4::5]                                         # closes at :34, :39, ... (end of each 5-minute bin)
    x = np.log(w.loc[take]).diff().iloc[1:]
    mk = np.log(m.loc[take]).diff().iloc[1:].to_numpy()[:, None]
    ok = np.isfinite(x.to_numpy()) & np.isfinite(mk)
    xv = np.where(ok, x.to_numpy(), 0.0)
    mv = np.where(ok, mk, 0.0)
    stats[d] = pd.DataFrame({"n": ok.sum(0), "sx": xv.sum(0), "sm": mv.sum(0), "sxm": (xv * mv).sum(0),
                             "smm": (mv * mv).sum(0)}, index=x.columns)
say("packs read", len(stats))
pack_days = sorted(stats)
beta = {}
for d in sorted(L.date.unique()):
    prior = [x for x in pack_days if x < d][-10:]
    if len(prior) < 3:
        continue
    tot = None
    for x in prior:
        tot = stats[x] if tot is None else tot.add(stats[x], fill_value=0.0)
    tot = tot[tot.n >= 150]
    n = tot.n
    cov = (tot.sxm - tot.sx * tot.sm / n) / (n - 1)
    var = (tot.smm - tot.sm ** 2 / n) / (n - 1)
    sl = (cov / var)[var > 0]
    for s, v in sl.items():
        beta[(d, s)] = v
pri = L.symbol.map(lambda s: float(ETF_BETA.get(str(s).upper(), 1.0)))
slope = pd.Series([beta.get(k, np.nan) for k in zip(L.date, L.symbol)], index=L.index)
L["beta_b"] = np.where(slope.notna(), np.clip(0.5 * pri + 0.5 * slope, -4, 4), pri)
say("lots with a fitted beta", int(slope.notna().sum()), "of", len(L))
L["mkt_rb"] = L.side * L.beta_b * L.spy_ret * L.entry / (L.entry - L.stop).abs()
L["r_adjb"] = L.r - L.mkt_rb
say("lots with market-adjusted R", int(L.r_adjb.notna().sum()))

keep = ["acct", "id", "strategy", "symbol", "date", "hm", "tb3", "side", "side_lbl", "graveyard", "arena_era",
        "tide3", "r", "r_gross", "r_adjb", "beta_b", "spy_ret", "stop_pct", "spread_frac", "c1_third", "c3_third",
        "c2_core", "before13", "c4_tide", "t_in", "ord"]
os.makedirs(OUT, exist_ok=True)
L[keep].to_parquet(os.path.join(OUT, "lots_b.parquet"))
days.to_csv(os.path.join(OUT, "spy_days_b.csv"), index=False)

# ---------------------------------------------------------------- what-if spread-gate blocks (run 2, NOT Live)
W = pd.concat(wi, ignore_index=True)
W["t_in"] = et(W["entry_time"])
W["date"] = W.t_in.dt.strftime("%Y-%m-%d")
W["hm"] = W.t_in.dt.hour * 60 + W.t_in.dt.minute
W = W[W.date <= "2026-11-19"].sort_values(["ord", "id"]).reset_index(drop=True)
W["key"] = W.strategy + "|" + W.symbol + "|" + W.date + "|" + W.t_in.dt.strftime("%H:%M")
W["graveyard"] = (W.acct == "graveyard").astype(int)
W["dup_all"] = W.duplicated("key", keep="first")
ar = W[W.graveyard == 0]
W["dup_arena"] = False
W.loc[ar.index, "dup_arena"] = ar.duplicated("key", keep="first")
W["tb3"] = np.where(W.hm < 630, "0950-1029", np.where(W.hm < 750, "1030-1229", "1230-close"))
say("what-if spread blocks to 11-19:", len(W), "Testing H", int((W.acct == "primary").sum()),
    "arena counted once", int(((W.graveyard == 0) & ~W.dup_arena).sum()),
    "entry before 09:50", int((W.hm < 590).sum()))
W[["acct", "id", "strategy", "symbol", "date", "hm", "tb3", "side", "graveyard", "r_multiple", "dup_all",
   "dup_arena"]].to_parquet(os.path.join(OUT, "whatif_b.parquet"))
open(os.path.join(OUT, "b_build_log.txt"), "w").write("\n".join(log) + "\n")
