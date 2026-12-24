"""B4 T5: the frozen finalists as setups through mcf/backtest/engine.py (PREREG T5: 0.5 x ATR stop, 15:55 exit, no target).
Outright = ETF leg. Hedged = plus a second engine run for SPY, opposite side, closed when the ETF leg closes, scaled by beta.
Source label: "Backtester on 10-year ETF bars". 1R = entry fill to stop (about 0.5 x ATR), NOT the 0.25 x ATR unit of T1.
Engine costs (1 bp + 1c each side, +2c on stops) + the T4 spread above $0.01 + fees. Educational only - not financial advice."""
import json, os, sys
from copy import deepcopy
from datetime import time
from multiprocessing import Pool
import numpy as np, pandas as pd
import lib
sys.path.insert(0, lib.HERE + "/../../../..")
from mcf.backtest.engine import Backtester
from mcf.config import load_config
from mcf.strategies.base import Signal, Strategy
SRC = "Backtester on 10-year ETF bars"
CFG = deepcopy(load_config()); CFG["universe"].update(min_atr_pct=0, min_avg_dollar_volume=0, extended_min_avg_dollar_volume=0); CFG["costs"]["min_price"] = 0
assert (CFG["costs"]["slippage_bps"], CFG["costs"]["slippage_per_share"], CFG["costs"]["stop_slippage_per_share"], CFG["costs"]["commission_per_share"]) == (1.0, .01, .02, 0.0)
BLOCKS = [(f"{y}-01-01", f"{y}-12-31") for y in range(2016, 2024)] + [("2024-01-01", "2024-10-31"), ("2025-03-01", "2025-12-31"), ("2026-01-01", "2026-12-23")]

class B4(Strategy):
    name = "B4"; max_signals_per_day = 1
    def eligible(self, ctx): return (ctx.symbol, ctx.date) in self.plan
    def generate(self, ctx):
        at, side, dist, exit_by = self.plan[(ctx.symbol, ctx.date)]       # dist = stop distance in raw $, known before entry
        i = np.flatnonzero(ctx.times() == at)
        if not len(i) or i[0] == 0: return []
        i = int(i[0])
        return [Signal(ctx.symbol, self.name, side, bar_index=i - 1, stop=float(ctx.bars["open"].iloc[i]) - side * dist, entry_type="market", exit_by=exit_by)]

def job(a):
    """One calendar block, preceded by up to 25 warm-up sessions (engine priors only; the plan carries its own ATR)."""
    plan, frames = a; return Backtester([B4(plan=plan)], CFG).run(frames)

def run(plan, bars):
    jobs = []
    for a, b in BLOCKS:                                                    # split into quarters to keep the engine fast
        for lo, hi in zip(pd.date_range(a, b, freq="QS"), list(pd.date_range(a, b, freq="QS")[1:]) + [pd.Timestamp(b) + pd.Timedelta(days=1)]):
            p = {k: v for k, v in plan.items() if lo.date() <= k[1] < hi.date()}
            if not p: continue
            fr = {}
            for s in {k[0] for k in p}:
                g = bars[s]; w = g.loc[(lo - pd.Timedelta(days=40)).strftime("%Y-%m-%d"):(hi - pd.Timedelta(days=1)).strftime("%Y-%m-%d")]; fr[s] = w
            jobs.append((p, fr))
    with Pool(os.cpu_count()) as ex: t = pd.concat(ex.map(job, jobs, chunksize=1), ignore_index=True)
    t["day"] = t.date.astype(str); assert not t.duplicated(["symbol", "day"]).any()
    return t

def raw_fills(t):   # undo the engine's cost model to get the before-cost fills
    ex = .01 + .02 * (t.exit_reason == "stop"); return (t.entry - t.side * .01) / (1 + t.side * 1e-4), (t.exit + t.side * ex) / (1 - t.side * 1e-4)

def leg(t, spread):
    """(before, spread + fees only, full) P/L of a leg as a fraction of its entry price."""
    e, x = raw_fills(t); g = t.side * (x - e) / e; f = lib.SEC + (lib.TAF + 2 * lib.CAT) / e
    full = t.side * (t.exit - t.entry) / e - np.maximum(spread - .01, 0) / e - f
    return g, g - np.maximum(spread, .01) / e - f, full

if __name__ == "__main__":
    fin = json.load(open(f"{lib.RES}/finalists.json"))["finalists"]; assert len(fin) == 2
    d = lib.load("ALL"); q = pd.read_csv(f"{lib.RES}/t4_spreads.csv", dtype={"year": str}).set_index(["sym", "year"]).spread_usd
    sel = {}
    for f in fin:
        p = lib.pick(d[d.c == f["c_minutes"]], f["leg"]); sel[f["id"]] = p[p.z.abs() >= 2].set_index("date").sort_index()
    bars = {}
    for s in sorted({x for p in sel.values() for x in p.sym} | {"SPY"}):
        r = pd.concat([pd.read_parquet(f"{lib.ROOT}/raw/{f}") for f in sorted(os.listdir(f"{lib.ROOT}/raw")) if f.split("_")[0] == s]).drop_duplicates(["date", "m"]).sort_values(["date", "m"])
        assert not ((r.date >= "2024-11-01") & (r.date <= "2025-02-28")).any()
        r.index = pd.DatetimeIndex(pd.to_datetime(r.date) + pd.to_timedelta(r.m, unit="min")).tz_localize("America/New_York")
        bars[s] = r.rename(columns=dict(o="open", h="high", l="low", c="close", v="volume"))[["open", "high", "low", "close", "volume"]]
    rows, yr, recon = [], [], {}
    for f in fin:
        p = sel[f["id"]]; sd = f["side"]; at = time((f["c_minutes"] + 5) // 60, (f["c_minutes"] + 5) % 60)
        D = lambda s: pd.Timestamp(s).date()
        # The ATR in $ uses the price known at c: the close of the bar ending at c
        pc = pd.Series([bars[s].close.get(pd.Timestamp(day).tz_localize("America/New_York") + pd.Timedelta(minutes=f["c_minutes"] - 5)) for day, s in p.sym.items()], index=p.index, dtype=float)
        assert pc.notna().all() and p.atr.notna().all()
        t = run({(s, D(day)): (at, sd, .5 * p.atr[day] * pc[day], time(15, 55)) for day, s in p.sym.items()}, bars).set_index("day").sort_index()
        skips = [dict(date=day, sym=p.sym[day], why="no entry bar" if np.isnan(p.px[day]) else "OTHER") for day in p.index.difference(t.index)]
        assert len(p) == len(t) + len(skips) and all(k["why"] != "OTHER" for k in skips), skips
        assert (t.symbol == p.sym.reindex(t.index)).all() and (t.entry_time.dt.time == at).all() and set(t.exit_reason) <= {"stop", "time", "eod"}
        # SPY leg: a stop 20% away is only a unit and never touched (wider = under 1 share, engine drops it); it closes at the open after the bar in which the ETF was stopped
        def spy_exit(r):
            if r.exit_reason != "stop": return time(15, 55)
            x = r.exit_time - pd.Timedelta(minutes=1) + pd.Timedelta(minutes=5); return min(x.time(), time(15, 55))
        h = run({("SPY", D(day)): (at, -sd, .2 * p.px_spy[day], spy_exit(r)) for day, r in t.iterrows()}, bars).set_index("day").sort_index()
        assert h.index.equals(t.index) and set(h.exit_reason) <= {"time", "eod"}
        b, y = p.beta.reindex(t.index), t.index.str[:4]
        sp = pd.Series(q.reindex(pd.MultiIndex.from_arrays([t.symbol, y])).to_numpy(), index=t.index); ss = pd.Series(q.reindex(pd.MultiIndex.from_arrays([["SPY"] * len(t), y])).to_numpy(), index=t.index)
        assert sp.notna().all() and ss.notna().all()
        A, S = leg(t, sp), leg(h, ss); e, x = raw_fills(t); e2, x2 = raw_fills(h); rk = (t.entry - t.stop).abs() / e
        # reconciliation with the panel: same entry price; trades that were not stopped must earn the panel's open-to-15:55 return
        w = t.exit_reason != "stop"; P = p.reindex(t.index)
        recon[f["id"]] = dict(planned=len(p), traded=len(t), skips=skips, max_entry_diff_bp=round(float((1e4 * (e / P.px - 1)).abs().max()), 4), not_stopped=int(w.sum()),
            max_eod_return_diff_bp=round(float((1e4 * (sd * (x / e - 1) - sd * P.f_e_eod))[w].abs().max()), 4), max_spy_eod_diff_bp=round(float((1e4 * (x2 / e2 - 1 - P.m_e_eod))[w].abs().max()), 4),
            r_check=round(float((t.side * (t.exit - t.entry) / (t.entry - t.stop).abs() - t.r_multiple).abs().max()), 6), median_1R_bp=round(float(1e4 * rk.median()), 1), median_1R_over_T1_unit=round(float((1e4 * rk / P.r_unit).median()), 2))
        assert recon[f["id"]]["max_entry_diff_bp"] < .01 and recon[f["id"]]["max_eod_return_diff_bp"] < .02 and recon[f["id"]]["max_spy_eod_diff_bp"] < .02
        stop = t.exit_reason == "stop"; ix = t.index
        PER = dict(FIT=ix <= "2021-12-31", UNSEEN=ix <= "2020-12-31", VALID=(ix >= "2022-01-01") & (ix <= "2024-10-31"), TEST=ix >= "2025-04-01"); PER["VALID+TEST"] = PER["VALID"] | PER["TEST"]
        for form in ("outright", "hedged twin"):
            V = [(a + b * s if form == "hedged twin" else a) for a, s in zip(A, S)]; R = [v / rk for v in V]
            for nm, m in PER.items():
                g, sf, u, ub = (lib.summary(k[m]) for k in (R[0], R[1], R[2], 1e4 * V[2]))
                rows.append(dict(source=SRC, finalist=f["id"], form=form, period=nm, trades=u["n"], before_R=g["mean"], before_t=g["t"], spread_fees_R=sf["mean"], spread_fees_t=sf["t"], full_R=u["mean"], full_day_t=u["t"], full_R_wo_best_day=u["wo1"],
                    full_R_wo_best_2_days=u["wo2"], best_day_share=u["best_share"], total_R=u["mean"] * u["n"], stop_share=stop[m].mean(), before_bp=1e4 * V[0][m].mean(), full_bp=ub["mean"], full_bp_t=ub["t"], detectable_R_pass=3.94 * u["se"], detectable_R_promising=3.08 * u["se"]))
            for k, v in R[2].groupby(y): yr.append(dict(source=SRC, finalist=f["id"], form=form, year=k, trades=len(v), full_R=v.mean(), stop_share=stop[v.index].mean()))
    T = pd.DataFrame(rows).round(4); T.to_csv(f"{lib.RES}/t5_backtester.csv", index=False)
    Y = pd.DataFrame(yr).round(4); Y.to_csv(f"{lib.RES}/t5_backtester_by_year.csv", index=False)
    json.dump(dict(source=SRC, setup="0.5 x ATR stop, 15:55 exit, no target (PREREG T5); the event-study finalists hold 60 minutes", unit="1R = entry fill to stop, about 0.5 x ATR",
        note="Educational only - not financial advice.", finalists=recon), open(f"{lib.RES}/t5_checks.json", "w"), indent=1)
    pd.set_option("display.width", 250, "display.max_columns", 30); print(json.dumps(recon, indent=1)); print(T.drop(columns="source").to_string()); print(Y.pivot_table(index="year", columns=["finalist", "form"], values="full_R").round(3))
