"""B11 setups: the 24 pre-registered fade / follow setups through mcf/backtest/engine.py on 5-minute SPY / QQQ bars.
Source label: "Backtester on 10-year index bars". Engine slippage is zero; LR8 costs (mcf.costs.lot_costs, fee rates of 2026-12-23) go on raw fills.
  python t3_setups.py fit     FIT only (bars after 2020 are cut before anything is computed) -> t3_fit.csv, finalists.json
  python t3_setups.py check   refuses unless finalists.json is pushed; scores the finalists once -> t3_check.csv, t3_years.csv, t3_bars.csv, t3_trades.csv
1R = spike size in $ (trigger close minus the close W minutes earlier), measured from the raw entry open. A day's R = average of its trades.
Educational only - not financial advice."""
import json, os, subprocess, sys
from copy import deepcopy
from datetime import time
from itertools import product
from multiprocessing import Pool
import numpy as np, pandas as pd
import lib
TRUNK = os.environ.get("B11_TRUNK", os.path.abspath(lib.HERE + "/../../../../../trunk")); sys.path.insert(0, TRUNK)
from mcf.backtest.engine import Backtester, Costs, simulate
from mcf.config import load_config
from mcf.costs import live_model, lot_costs
from mcf.strategies.base import Signal, Strategy
SRC = "Backtester on 10-year index bars"; FEE_DAY = "2026-12-23"
LIVE = load_config(); MODEL = live_model(LIVE); CFG = deepcopy(LIVE)
CFG["universe"].update(min_atr_pct=0, min_avg_dollar_volume=0, extended_min_avg_dollar_volume=0)
CFG["costs"].update(slippage_bps=0, slippage_per_share=0, stop_slippage_per_share=0, extended_slippage_per_share=0, commission_per_share=0, min_price=0)
CFG["account"].update(starting_equity=1e8, max_daily_loss_r=None, max_concurrent_positions=99, max_trades_per_day=99)   # nothing is ever blocked or sized to zero
SETUPS = {f"{s}|W{W}k{k}|{e}|{x}": (s, W, k, e, x) for s, (W, k), e, x in product(("fade", "follow"), ((15, 3), (30, 3), (15, 4)), ("next", "third"), ("eod", "1R"))}
assert len(SETUPS) == 24
KEEP = "strategy symbol side day entry_time entry dist stop exit_time raw_exit exit_reason gross_R cost_bp R".split()
hhmm = lambda m: time(int(m) // 60, int(m) % 60)

class Plan(Strategy):
    """Fixed plan {(sym, date): (entry minute, side, 1R in $, has target)}; stop and target are set from the raw entry open."""
    max_signals_per_day = 1
    def eligible(self, ctx): return (ctx.symbol, ctx.date) in self.plan
    def generate(self, ctx): return [sig(self.name, ctx.symbol, ctx.bars, ctx.times(), *self.plan[(ctx.symbol, ctx.date)])]
def sig(name, sym, bars, times, m, side, dist, tgt):
    i = int(np.flatnonzero(times == hhmm(m))[0]); o = float(bars["open"].iloc[i])
    # target: must trade THROUGH by $0.01, so the engine sees target + 1c; the fill is booked back at the target in cost()
    return Signal(sym, name, side, bar_index=i - 1, stop=round(o - side * dist, 6), target=round(o + side * (dist + .01), 6) if tgt else None, exit_by=time(15, 55))
class EachAlone(Backtester):
    """Each setup is its own book: no setup blocks another one."""
    def allocate(self, c): return pd.concat([super(EachAlone, self).allocate([t for t in c if t.strategy == s.name]) for s in self.strategies], ignore_index=True)

def frames(D):
    out = {}
    for s, d in D.items():
        assert not ((d.date >= "2024-11-01") & (d.date <= "2025-02-28")).any()
        d = d[(d.m >= 570) & (d.m <= 955)]; ix = pd.DatetimeIndex(pd.to_datetime(d.date) + pd.to_timedelta(d.m, unit="min")).tz_localize("America/New_York")
        out[s] = pd.DataFrame(d[["o", "h", "l", "c", "v"]].to_numpy(float), index=ix, columns=["open", "high", "low", "close", "volume"])
    return out

def make_plan(E, W3, setup, late=0):
    """Entry minute, side and 1R per event. W3[sym] = wide closes. late=1 enters one bar later."""
    s, W, k, ent, ex = SETUPS[setup]; p = {}; none = 0
    for r in E[W, k].itertuples():
        c = W3[r.sym].loc[r.date]; size = abs(c[r.m] - c[r.m - W]); side = r.dir * (1 if s == "follow" else -1); m = r.m
        if ent == "third":
            hit = [j for j in range(r.m + 5, r.m + 65, 5) if side * (c[j] - c[r.m]) >= size / 3 - 1e-9]
            if not hit: none += 1; continue
            m = hit[0]
        p[(r.sym, pd.Timestamp(r.date).date())] = (m + 5 + 5 * late, side, float(size), ex == "1R")
    return p, none

def job(a):
    plans, fr = a; return EachAlone([type("P", (Plan,), dict(name=n))(plan=p) for n, p in plans.items()], CFG).run(fr)
def run(plans, F):
    """Engine run by quarter (with 40 calendar days of warm-up bars for its priors), 4 processes."""
    jobs = []
    for q in sorted({(d.year, (d.month - 1) // 3) for p in plans.values() for _, d in p}):
        lo = pd.Timestamp(q[0], 3 * q[1] + 1, 1); hi = lo + pd.offsets.QuarterBegin(startingMonth=1)
        pp = {n: {k: v for k, v in p.items() if lo.date() <= k[1] < hi.date()} for n, p in plans.items()}; pp = {n: p for n, p in pp.items() if p}
        jobs.append((pp, {s: f.loc[(lo - pd.Timedelta(days=40)).strftime("%Y-%m-%d"):(hi - pd.Timedelta(days=1)).strftime("%Y-%m-%d")] for s, f in F.items()}))
    with Pool(4) as ex: t = pd.concat(ex.map(job, jobs, chunksize=1), ignore_index=True)
    want = {(n, s, d) for n, p in plans.items() for s, d in p}; got = set(zip(t.strategy, t.symbol, t.date)); assert want == got and len(got) == len(t), (len(want), len(t), sorted(want - got)[:5])
    t["day"] = t.date.astype(str); t["dist"] = [plans[n][s, d][2] for n, s, d in zip(t.strategy, t.symbol, t.date)]
    return cost(t)
def cost(t):
    """Raw fills -> net R with LR8 costs per share."""
    assert set(t.exit_reason) <= {"stop", "target", "time"}, set(t.exit_reason)
    x = np.where(t.exit_reason == "target", t.exit - t.side * .01, t.exit); t["raw_exit"] = x
    why = t.exit_reason.map(dict(stop="stop", target="target", time="flatten"))
    c = np.array([lot_costs(int(s), e, 1.0, [(1.0, px, w)], None, FEE_DAY, MODEL)["total"] for s, e, px, w in zip(t.side, t.entry, x, why)])
    t["cost_bp"] = 1e4 * c / t.entry; t["gross_R"] = t.side * (x - t.entry) / t.dist; t["R"] = t.gross_R - c / t.dist; t["net_bp"] = t.R * t.dist / t.entry * 1e4
    return t

def stats(t):
    """Day-level summary."""
    g = t.groupby("day"); r = g.R.mean(); n = len(r)
    if n < 3: return dict(days=n, trades=len(t), avg_R=r.mean())
    q = r.sort_values(ascending=False); tot = r.sum()
    return dict(days=n, trades=len(t), avg_R=r.mean(), day_t=r.mean() / (r.std() / n ** .5), wo_best_day=q.iloc[1:].mean(), wo_best_2=q.iloc[2:].mean(), best_day=q.index[0], best_day_R=q.iloc[0],
                best_day_share=q.iloc[0] / tot if tot > 0 else np.nan, gross_R=g.gross_R.mean().mean(), net_bp=g.net_bp.mean().mean(), cost_bp=t.cost_bp.mean(), green_days=(r > 0).mean(), stop_share=(t.exit_reason == "stop").mean(), target_share=(t.exit_reason == "target").mean(), median_1R_bp=(1e4 * t.dist / t.entry).median())

def load(fit):
    D = {s: lib.bars(s) for s in ("SPY", "QQQ")}
    if fit: D = {s: d[d.date <= "2020-12-31"].reset_index(drop=True) for s, d in D.items()}
    E = {c: pd.concat([lib.events(s, *c, D[s]) for s in D]) for c in ((15, 3), (30, 3), (15, 4))}
    return D, E, {s: lib.wide(d, "c") for s, d in D.items()}, frames(D)

def fit():
    D, E, W3, F = load(True); assert max(d.date.max() for d in D.values()) <= "2020-12-31"
    P = {n: make_plan(E, W3, n) for n in SETUPS}; t = run({n: p[0] for n, p in P.items()}, F)
    T = pd.DataFrame([dict(source=SRC, setup=n, split="FIT", events=len(P[n][0]) + P[n][1], no_entry=P[n][1], **stats(t[t.strategy == n])) for n in SETUPS])
    T["qualifies"] = (T.days >= 40) & (T.avg_R > 0); T = T.sort_values("day_t", ascending=False); T.round(4).to_csv(lib.RES + "/t3_fit.csv", index=False)
    q = T[T.qualifies].head(2)
    if len(q): fin, can = list(q.setup), True
    else: fin, can = [T[T.setup.str.startswith(s + "|")].setup.iloc[0] for s in ("fade", "follow")], False
    t[t.strategy.isin(fin)][KEEP].to_csv(lib.RES + "/t3_fit_trades.csv", index=False)
    json.dump(dict(source=SRC, rule="two best by FIT day t, >= 40 days, average > 0 (PREREG Setups)", qualifying=int(T.qualifies.sum()), finalists=fin, can_pass=can, note="Frozen before any CHECK number. Educational only - not financial advice."), open(lib.RES + "/finalists.json", "w"), indent=1)
    pd.set_option("display.width", 250, "display.max_columns", 30); print(T.drop(columns="source").round(3).to_string()); print(open(lib.RES + "/finalists.json").read())

def placebo(a):
    """One trade on every non-spike day of its index and year: same minute, side, exit, stop in %. Uses the engine's simulate()."""
    trades, days = a; out = []
    for r in trades:
        pct = r["dist"] / r["entry"]; m = r["entry_time"].hour * 60 + r["entry_time"].minute; rows = []
        for b in days[r["symbol"], r["day"][:4]]:
            o = float(b["open"].iloc[(m - 570) // 5]); d = pct * o
            z = simulate(sig("p", r["symbol"], b, np.array(b.index.time), m, r["side"], d, r["tgt"]), b, time(15, 55), Costs(0, 0, 0)); rows.append((z.side, z.entry, z.exit, z.exit_reason, d))
        out.append(cost(pd.DataFrame(rows, columns="side entry exit exit_reason dist".split())).R.to_numpy())
    return out

def check():
    J = json.load(open(lib.RES + "/finalists.json")); git = lambda *a: subprocess.run(["git", "-C", lib.HERE, *a], capture_output=True, text=True, check=True).stdout
    rel = os.path.relpath(lib.RES + "/finalists.json", git("rev-parse", "--show-toplevel").strip())
    assert git("show", "origin/claude/charming-mccarthy-i3rhhr:" + rel) == open(lib.RES + "/finalists.json").read(), "finalists not pushed"
    D, E, W3, F = load(False); fin = J["finalists"]
    t = run({n: make_plan(E, W3, n)[0] for n in fin}, F); late = run({n: make_plan(E, W3, n, late=1)[0] for n in fin}, F)
    for x in (t, late): x["split"] = lib.split(x.day.values)
    c = W3["SPY"]; up = c[955] > c[585]                                         # SPY 09:50 -> close
    rows, yrs, bars = [], [], []; rng = np.random.default_rng(11)
    sess = {s: {str(d): g for d, g in f.groupby(f.index.date)} for s, f in F.items()}
    P1 = pd.read_csv(lib.RES + "/t3_fit.csv").set_index("setup")
    for n in fin:
        a = t[t.strategy == n].copy(); assert abs(stats(a[a.split == "FIT"])["avg_R"] - P1.avg_R[n]) < 1e-3
        W, k = SETUPS[n][1:3]; pr = a[a.split != "RECENT"]; rc = a[a.split == "RECENT"]; u = pr.day.map(up); L = late[late.strategy == n]
        cuts = {"FIT": pr[pr.split == "FIT"], "CHECK": pr[pr.split == "CHECK"], "FIT+CHECK": pr, "RECENT": rc, "RECENT w/o 2 discovery days": rc[~rc.day.isin(lib.DISCOVERY)], "RECENT discovery days only": rc[rc.day.isin(lib.DISCOVERY)],
                "FIT+CHECK SPY-up days": pr[u], "FIT+CHECK SPY-down days": pr[~u], "FIT+CHECK one bar late": L[L.split != "RECENT"], "CHECK one bar late": L[L.split == "CHECK"]}
        S = {q: stats(x) for q, x in cuts.items()}; rows += [dict(source=SRC, setup=n, sample=q, **v) for q, v in S.items()]
        y = a.groupby([a.day.str[:4], "day"]).R.mean().groupby(level=0).agg(["mean", "size", "sum"]); yrs += [dict(source=SRC, setup=n, year=i, avg_R=v["mean"], days=int(v["size"]), total_R=v["sum"]) for i, v in y.iterrows()]
        # random-day control (days with a missing 5-minute bar are left out of the pool)
        ev = {s: set(E[W, k][E[W, k].sym == s].date) for s in F}; days = {}
        for s in F:
            for dd, g in sess[s].items():
                if dd not in ev[s] and dd < "2024-11-01" and len(g) == 78: days.setdefault((s, dd[:4]), []).append(g)
        tr = pr.assign(tgt=SETUPS[n][4] == "1R")[["symbol", "side", "day", "entry", "entry_time", "dist", "tgt"]].to_dict("records")
        with Pool(4) as ex: pools = [r for o in ex.map(placebo, [(tr[i:i + 20], days) for i in range(0, len(tr), 20)], chunksize=1) for r in o]
        draws = np.stack([p[rng.integers(0, len(p), 1000)] for p in pools])      # trades x runs
        dm = pd.DataFrame(draws).groupby(pr.day.values).mean().mean().to_numpy(); act = S["FIT+CHECK"]["avg_R"]; p95 = float(np.quantile(dm, .95))
        y9 = y.loc["2016":"2024", "mean"]; C, X = S["CHECK"], S["FIT+CHECK"]
        for nm, val, ok in [("CHECK net R > 0", C["avg_R"], C["avg_R"] > 0), ("CHECK day t >= 2.52", C["day_t"], C["day_t"] >= 2.52), ("w/o best day > 0 (FIT+CHECK)", X["wo_best_day"], X["wo_best_day"] > 0),
                            ("best-day share < 50% (FIT+CHECK)", X["best_day_share"], X["best_day_share"] < .5), ("positive years >= 6 of 9", int((y9 > 0).sum()), (y9 > 0).sum() >= 6),
                            ("SPY-up days > 0", S["FIT+CHECK SPY-up days"]["avg_R"], S["FIT+CHECK SPY-up days"]["avg_R"] > 0), ("SPY-down days > 0", S["FIT+CHECK SPY-down days"]["avg_R"], S["FIT+CHECK SPY-down days"]["avg_R"] > 0),
                            (f"above 95th pct of 1,000 random-day runs ({p95:.4f}; mean {dm.mean():.4f})", act, act > p95), ("one bar late > 0 (FIT+CHECK)", S["FIT+CHECK one bar late"]["avg_R"], S["FIT+CHECK one bar late"]["avg_R"] > 0),
                            ("days a year >= 5", X["days"] / 8.83, X["days"] / 8.83 >= 5)]: bars.append(dict(source=SRC, setup=n, bar=nm, value=val, ok=bool(ok)))
        bars.append(dict(source=SRC, setup=n, bar="random-day percentile (info)", value=float((dm < act).mean()), ok=""))
        print(n, "same entry minute, non-spike days per pool", min(map(len, pools)), max(map(len, pools)))
    pd.DataFrame(rows).round(4).to_csv(lib.RES + "/t3_check.csv", index=False); pd.DataFrame(yrs).round(4).to_csv(lib.RES + "/t3_years.csv", index=False); B = pd.DataFrame(bars).round(4); B.to_csv(lib.RES + "/t3_bars.csv", index=False)
    t[["split"] + KEEP].round(6).to_csv(lib.RES + "/t3_trades.csv", index=False)
    pd.set_option("display.width", 250, "display.max_columns", 30, "display.max_colwidth", 80); print(pd.DataFrame(rows).drop(columns="source").round(3).to_string()); print(pd.DataFrame(yrs).pivot(index="year", columns="setup", values=["avg_R", "days"]).round(3)); print(B.drop(columns="source").to_string())
if __name__ == "__main__": dict(fit=fit, check=check)[sys.argv[1]]()
