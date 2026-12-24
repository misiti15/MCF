"""B5 finalists as setups through mcf/backtest/engine.py (PREREG T5: stop 0.5 x ATR = 1R, exit 15:55, no target).
Source label: '2-year backtest (mcf Backtester, 5-minute bars)'. Engine costs are zero; the PREREG costs are charged once afterwards,
with max($0.02, 4 bp) in place of the market-exit cost when the stop is hit. One value per day (mean R of that day's trades).
'sample' = at most 60 names per day per finalist (fixed seed) through Backtester.run. 'all names' = every pick through the engine's own
simulate(), asserted identical to Backtester.run on the sample. Warm-up: 15 dummy one-bar sessions per symbol carrying the panel's previous
close and ATR, because the engine will not trade a symbol without 14 earlier sessions. They only label engine priors; the plan has its own ATR.
Usage: B5_DATA=<dir> python bt_engine.py. Educational only - not financial advice."""
import json, sys
from copy import deepcopy
from datetime import time
from multiprocessing import Pool
import numpy as np, pandas as pd
import lib, rules
sys.path.insert(0, lib.ROOT)
from mcf.backtest.engine import Backtester, simulate
from mcf.config import load_config
from mcf.strategies.base import Signal, Strategy
SRC = "2-year backtest (mcf Backtester, 5-minute bars)"; SEED, CAP = 20261224, 60; COL = ["open", "high", "low", "close", "volume"]
CFG = deepcopy(load_config())
CFG["universe"].update(min_atr_pct=0, min_avg_dollar_volume=0, extended_min_avg_dollar_volume=0, extended_min_rvol=0)
CFG["costs"].update(slippage_bps=0, slippage_per_share=0, stop_slippage_per_share=0, extended_slippage_per_share=0, commission_per_share=0, min_price=0)
CFG["account"].update(starting_equity=1e9, max_concurrent_positions=10**6, slots=1, max_positions_per_strategy=10**6, max_trades_per_day=10**6, max_daily_loss_r=1e9)
def signal(sym, bars, k, side, atr):
    """Decision on the bar before the entry bar k+2; the stop hangs on the entry open. None if either bar has no print."""
    at = time((570 + 5 * (k + 2)) // 60, (570 + 5 * (k + 2)) % 60); i = np.flatnonzero(bars.index.time == at)
    if not len(i) or i[0] == 0: return None
    i = int(i[0]); return Signal(sym, "B5", side, bar_index=i - 1, stop=float(bars["open"].iloc[i]) - side * .5 * atr, entry_type="market", exit_by=time(15, 55))
class B5(Strategy):
    name = "B5"; max_signals_per_day = 1
    def eligible(self, ctx): return (ctx.symbol, str(ctx.date)) in self.plan
    def generate(self, ctx): s = signal(ctx.symbol, ctx.bars, *self.plan[(ctx.symbol, str(ctx.date))]); return [s] if s else []
def job(a):
    d, picks = a; z = lib.day(d); ix = {s: i for i, s in enumerate(z["sym"])}; tt = pd.Timestamp(d + " 09:30", tz="America/New_York") + pd.to_timedelta(np.arange(78) * 5, unit="min"); out = []
    wd = pd.bdate_range(end=pd.Timestamp(d) - pd.Timedelta(days=1), periods=15) + pd.Timedelta(hours=9.5); wd = wd.tz_localize("America/New_York")
    def frame(s):
        i = ix[s]; f = pd.DataFrame({n: z[c][i].astype(float) for n, c in zip(COL, "ohlcv")}, index=tt); return f[f.open.notna()]
    for f, g in picks:
        F = {s: frame(s) for s in g.sym}; P = {s: (int(k), int(sd), float(a)) for s, k, sd, a in zip(g.sym, g.k, g.side, g.atr)}
        A = [x for s in g.sym if (q := signal(s, F[s], *P[s])) and (x := simulate(q, F[s], time(15, 55), 0.))]
        A = pd.DataFrame([dict(sym=x.symbol, entry=x.entry, stop=x.stop, exit=x.exit, why=x.exit_reason, xt=str(x.exit_time.time()), gR=x.r_multiple) for x in A])
        S = g.sym[g["sample"]]; fr = {}
        for s in S:
            pc, at = float(z["pc"][ix[s]]), float(z["atr"][ix[s]]); w = pd.DataFrame(dict(open=pc, high=pc + at / 2, low=pc - at / 2, close=pc, volume=1e6), index=wd); fr[s] = pd.concat([w, F[s]])
        B = Backtester([B5(plan={(s, d): P[s] for s in S})], CFG).run(fr).set_index("symbol")
        M = A[A.sym.isin(set(S))].set_index("sym"); assert set(M.index) == set(B.index), (d, f, set(M.index) ^ set(B.index))
        B = B.reindex(M.index); assert np.allclose(B.r_multiple, M.gR, atol=1e-6) and (B.exit_reason == M.why).all()
        out.append(g.merge(A, on="sym", how="left").assign(finalist=f))
    return pd.concat(out)
if __name__ == "__main__":
    fin = json.load(open(lib.RES + "/finalists.json"))["finalists"]; rng = np.random.default_rng(SEED); L = []; J = {}
    for p in ("FIT", "TEST"):
        t = rules.prep("ev", p)
        for f in fin:
            feat, q, form, ex, dr = f.split("|"); assert (form, ex, dr) == ("out", "c", "with")
            g = t[t["q" + feat] == int(q)].copy(); g["side"] = g.s.astype(int); g = g[(g.side > 0) | g.etb]
            g["sample"] = False; g.loc[np.concatenate([rng.permutation(x.index.to_numpy())[:CAP] for _, x in g.groupby("day")]), "sample"] = True
            g["cost_mkt"] = lib.cost_bp(g, g.side)
            for d, x in g.groupby("day"): J.setdefault(d, []).append((f, x[["day", "period", "k", "s", "sym", "atr", "px", "side", "sample", "cost_mkt", "rc"]]))
    with Pool(4) as ex: T = pd.concat(ex.map(job, sorted(J.items()), chunksize=1), ignore_index=True)
    miss = int(T.entry.isna().sum()); T = T[T.entry.notna()].copy(); st = T.why == "stop"
    c = T.cost_mkt + st * (np.maximum(4, 200 / T.px) - np.maximum(1, 100 / T.px)); T["costR"] = c / 1e4 * T.entry / (T.entry - T.stop).abs(); T["netR"] = T.gR - T.costR
    chk = dict(source=SRC, picks_without_a_trade=miss, max_entry_diff_bp=float((1e4 * (T.entry / T.px - 1)).abs().max()), exits=T.why.value_counts().to_dict(),
        max_unstopped_return_diff_bp=float((1e4 * T.side * (T.exit / T.entry - 1) - T.side * T.rc)[~st & (T.rc.abs() < 1999)].abs().max()), clipped_in_event_study=int((T.rc.abs() >= 1999).sum()),
        worst_gross_R=float(T.gR.min()), best_gross_R=float(T.gR.max()), sample_trades_equal_to_Backtester_run=int(T["sample"].sum()), note="Educational only - not financial advice")
    R = []
    for f in fin:
        for nm, m in (("sample", T["sample"]), ("all names", T["sample"] | True)):
            for turn, w in (("all", T.side != 0), ("turn up", T.side > 0), ("turn down", T.side < 0)):
                for p in ("FIT", "TEST", "pooled"):
                    x = T[(T.finalist == f) & m & w & ((T.period == p) | (p == "pooled"))]; D = x.groupby("day")[["gR", "netR", "costR"]].mean(); n, g = lib.stats(D.netR), lib.stats(D.gR)
                    R.append(dict(source=SRC, finalist=f, names=nm, turn=turn, period=p, trades=len(x), days=n["n"], gross_R=g["mean"], gross_t=g["t"], net_R=n["mean"], day_t=n["t"], net_wo1=n["wo1"], net_wo2=n["wo2"],
                        best_share=n["best_share"], best_day=D.netR.idxmax(), green=round((D.netR > 0).mean(), 2), cost_R=round(D.costR.mean(), 3), trade_gross_R=round(x.gR.mean(), 3), trade_net_R=round(x.netR.mean(), 3), stop_share=round((x.why == "stop").mean(), 3)))
    R = pd.DataFrame(R); R.to_csv(lib.RES + "/bt_engine.csv", index=False); json.dump(chk, open(lib.RES + "/bt_checks.json", "w"), indent=1)
    T.to_parquet(lib.DATA + "/bt_trades.parquet"); pd.set_option("display.width", 260, "display.max_columns", 30); print(json.dumps(chk, indent=1)); print(R.drop(columns="source").to_string())
