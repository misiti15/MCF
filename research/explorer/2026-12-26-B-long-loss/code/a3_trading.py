"""B15 S3 trading cost: exact re-split of trading (= fill - cost) per Live lot into entry pieces, exit pieces and the LR8 model. Descriptive only, every cell counted.
Entry: drift_in = last completed close -> quote mid at the decision (timing, not a fee), half_in = mid -> bid/ask paid, slip_in = quoted price -> real fill.
Exit: slip_out = fill against its own level (stop, target) or, for flatten/timestop, half the ENTRY quote's spread (assumption: no exit quote is stored); travel_out = last completed close -> that level (move inside the exit minute, not a fee).
fee_* = LR8 model. friction = half_in + slip_in + slip_out - model; timing = drift_in + travel_out + tiny rounding rest. friction + timing = trading, exactly.
"trail" = a stop exit filled > 0.1R better than the journal stop: a trailed stop whose level is not in the journal; its slip_out is taken as half the entry spread. A split-adjusted bar pack (|quote / close| > 15% apart) is rescaled to the quote.
trading1 = trading with the exit read at the first close AT/AFTER the fill (critic); cost_int = trading with both ends read at the straight-line price between the two closes around each fill.
Educational only - not financial advice."""
import json, os, sys, warnings
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
import lib15
S = Path(os.environ["B15"]); sys.path.insert(0, os.environ["MCF_ROOT"])
from mcf.config import load_config
from mcf.costs import lot_costs, live_model, parts_from_row
warnings.filterwarnings("ignore"); NC = [0]; OUT = lib15.RES
BAD = ["2026-12-02", "2026-12-15"]      # the 1-minute packs of these two days STOP at 12:02 and 10:43 ET: the build carries the last price forward, so market/group/pick ~ 0 and the whole move lands in fill. Left out of every table unless marked "as built"
def bars(a):
    d, y = a; b = pd.read_parquet(S / f"bars/1min-{d}.parquet", columns=["symbol", "ts", "open", "close"]); b = b[b.symbol.isin(set(y.symbol) | {"SPY"})]; t = b.ts.dt.tz_convert("America/New_York"); b["m"] = t.dt.hour * 60 + t.dt.minute - 570; b = b[(b.m >= 0) & (b.m < 390)]
    C = b.pivot(index="m", columns="symbol", values="close").reindex(range(390)); O = b.sort_values("m").groupby("symbol").open.first(); M = np.vstack([O.reindex(C.columns).to_numpy()[None], C.ffill().to_numpy()]); j = C.columns.get_indexer(y.symbol); sp = C.columns.get_loc("SPY")
    me, mx = [np.clip((y[k] // 60).astype(int).to_numpy(), 0, 390) for k in ("es", "xs")]; up = lambda m: np.minimum(m + 1, 390)
    return y.assign(c0=M[me, j], c0n=M[up(me), j], c1=M[mx, j], c1n=M[up(mx), j], spx=M[up(mx), sp] / M[me, sp] - M[mx, sp] / M[me, sp])
def prep():
    x = lib15.load(); cfg = live_model(load_config())
    with Pool(3) as p: x = pd.concat(p.map(bars, list(x.groupby("date"))), ignore_index=True)
    def js(m):
        try: return json.loads(m[:m.rindex("}") + 1])
        except Exception: return {}
    q = x.meta.fillna("").map(js); x["bid"] = q.map(lambda v: v.get("bid", np.nan)); x["ask"] = q.map(lambda v: v.get("ask", np.nan)); x["bar_age"] = q.map(lambda v: v.get("bar_age_min", np.nan)); mid = (x.bid + x.ask) / 2; s, D = x.side, x.D; k = mid / x.c0; k = k.where(np.log(k).abs() > .15, 1.).fillna(1.); print("rescaled lots (split-adjusted packs)", int((k != 1).sum()))
    for c in ("c0", "c0n", "c1", "c1n"): x[c] = x[c] * k
    x["spr_bp"] = (x.ask - x.bid) / mid * 1e4; x["D_bp"] = D / x.entry * 1e4; x["spr_D"] = (x.ask - x.bid) / D
    x["scr"] = (2 * (.01 + mid / 1e4) + .02) / (mid - x.stop).abs()                       # the 0.15R filter's own formula (decision price ~ quote mid)
    x["ex"] = x.exit_reason.where(~x.meta.fillna("").str.contains("exit_parts") & ~x.exit_reason.str.startswith("scaled"), "in parts").replace("spy_exit", "flatten"); x.loc[(x.ex == "stop") & (s * (x.exit - x.stop) / D > .1), "ex"] = "trail"
    touch = np.where(s == 1, x.ask, x.bid); x["drift_in"] = s * (x.c0 - mid) / D; x["half_in"] = -(x.ask - x.bid) / 2 / D; x["slip_in"] = s * (touch - x.entry) / D
    lev = np.select([x.ex == "stop", x.ex == "target", x.ex == "in parts"], [x.stop, x.target, x.exit], x.exit + s * (x.ask - x.bid) / 2); x["slip_out"] = s * (x.exit - lev) / D; x["travel_out"] = s * (lev - x.c1) / D
    c = [lot_costs(int(r.side), r.entry, r.shares, parts_from_row(r), None if pd.isna(r.target) else r.target, max(r.date, "2026-11-12"), cfg) for r in x.itertuples()]; risk = D * x.shares.abs()
    for a, ks in (("fee_entry", ["entry"]), ("fee_exit", ["stop", "market"]), ("fee_target", ["target"]), ("fee_reg", ["sec", "taf", "cat"])): x[a] = -np.array([sum(v[k] for k in ks) for v in c]) / risk
    F = ["fee_entry", "fee_exit", "fee_target", "fee_reg"]; x["fee_rest"] = -x.cost - x[F].sum(axis=1)      # booked cost - rebuilt model (should be ~0)
    x["friction"] = x[["half_in", "slip_in", "slip_out"]].sum(axis=1) - x.cost; x["timing"] = x.trading - x.friction; x["round_rest"] = x.timing - x.drift_in - x.travel_out
    own1 = x.w * (x.c1n - x.c1) / x.c0; x["trading1"] = x.trading - own1; x["pick1"] = x.pick + own1 - x.w * x.beta * x.spx
    f0, f1 = (x.es % 60) / 60, (x["xs"] % 60) / 60; p0, p1 = x.c0 + f0 * (x.c0n - x.c0), x.c1 + f1 * (x.c1n - x.c1); x["cost_int"] = x.gross - s * (p1 - p0) / D - x.cost; x["in_int"] = s * (p0 - x.entry) / D; x["out_int"] = s * (x.exit - p1) / D; x["trading_rest"] = x.r - x.trading
    x["fric_bp"] = x.friction * x.D_bp; x["trad_bp"] = x.trading * x.D_bp; x["trad1_bp"] = x.trading1 * x.D_bp; return x
def tab(rows, cols, name):
    o = []
    for lab, q in rows:
        for c in cols:
            if q[c].notna().sum() >= 1: o.append({**lab, "part": c, **lib15.stat(q[c], q.date)}); NC[0] += 1
    o = pd.DataFrame(o); o.to_csv(OUT / f"a3_trading_{name}.csv", index=False); print("\n==", name); L = list(rows[0][0]); print(o.pivot_table(index=[k for k in L], columns="part", values="avg", sort=False)[[c for c in cols if c in set(o.part)]].round(3).to_string()); return o
PC = ["r", "trading", "trading1", "cost_int", "friction", "timing", "half_in", "slip_in", "slip_out", "fee_entry", "fee_exit", "fee_target", "fee_reg", "fee_rest", "drift_in", "travel_out", "round_rest", "in_int", "out_int"]
def diff(q, c):
    a, b = [lib15.stat(q[q.arena == v][c], q[q.arena == v].date) for v in (True, False)]; NC[0] += 1; return dict(part=c, arena=a["avg"], pre=b["avg"], diff=a["avg"] - b["avg"], t=(a["avg"] - b["avg"]) / (a["se"] ** 2 + b["se"] ** 2) ** .5)
if __name__ == "__main__":
    pd.set_option("display.width", 260); pd.set_option("display.max_columns", 60); x = prep(); x["per"] = np.where(x.arena, "ARENA", "PRE"); x["sd"] = np.where(x.side == 1, "long", "short"); n0 = len(x); x = x[x.bid.notna()].reset_index(drop=True); print("no quote stored:", n0 - len(x))
    print("gap friction+timing-trading", (x.friction + x.timing - x.trading).abs().max(), "| booked - rebuilt LR8 q99/max", x.fee_rest.abs().quantile([.99, 1]).round(4).tolist(), "| round_rest q99/max", x.round_rest.abs().quantile([.99, 1]).round(4).tolist()); X = x; b = X[X.date.isin(BAD)]; print("truncated days: lots", len(b), "long", int((b.side == 1).sum()))
    grp = lambda q, ks: [(dict(zip(["side", "per"] + ks, k)), g) for k, g in q.groupby(["sd", "per"] + ks, observed=True) if len(g) >= 20]; P5 = ["r", "market", "group", "pick", "fill", "cost", "trading", "trading1"]
    tab([({"side": a, "days_used": l}, g[g.sd == a]) for a in ("long", "short") for l, g in (("ARENA as built 17", X[X.arena]), ("only the 2 truncated", b), ("ARENA without them 15", X[X.arena & ~X.date.isin(BAD)]), ("ARENA prereg sensitivity", X[X.arena & ~X.date.isin(lib15.EXCL)]))], P5, "truncated")
    x = X[~X.date.isin(BAD)].reset_index(drop=True); A = tab(grp(x, []), PC, "pieces"); print(A[A.part.isin(["r", "trading", "trading1", "cost_int", "friction", "timing", "half_in", "slip_out", "drift_in", "travel_out", "in_int"])][["side", "per", "part", "n", "days", "avg", "se", "wo_best", "best_share", "day_t"]].round(3).to_string())
    E = tab(grp(x, ["ex"]), PC + ["pick", "pick1"], "exit"); print(E[E.part.isin(["trading", "trading1", "friction"])][["side", "per", "ex", "part", "n", "days", "avg", "wo_best", "best_share", "day_t"]].round(3).to_string())
    y = x.copy(); y[["r", "trading", "trading1", "friction", "timing"]] = y[["r", "trading", "trading1", "friction", "timing"]].clip(-3, 3); tab(grp(y, []), ["r", "trading", "trading1", "friction", "timing"], "clip3")
    print("\nper-lot spread (sd):", x.groupby(["sd", "per"])[["friction", "timing", "drift_in", "travel_out", "trading"]].std().round(3).to_string()); med = x.groupby(["sd", "per"])[["D_bp", "D_atr", "spr_bp", "spr_D", "scr", "entry"]].median(); med.to_csv(OUT / "a3_trading_medians.csv"); print(med.round(3))
    L = x[(x.side == 1) & ~x.arena]; T = ["r", "trading", "trading1", "friction", "timing", "trading_rest", "fric_bp", "D_bp"]
    for c in ("D_bp", "D_atr", "spr_bp", "spr_D"): cut = L[c].quantile([.2, .4, .6, .8]).round(4).tolist(); x[c + "_q"] = pd.cut(x[c], [-1] + cut + [1e9], labels=[f"{i}" for i in range(1, 6)]).astype(str); print(c, "cuts (PRE long quintiles)", cut); o = tab(grp(x, [c + "_q"]), T, "by_" + c); print(o[o.part == "r"].pivot_table(index=["side", "per"], columns=c + "_q", values="n").to_string())
    x["flt"] = np.where(x.scr > .15, "over 0.15R", "within"); o = tab(grp(x, ["flt"]), ["r", "trading", "trading1", "friction", "timing", "D_bp", "spr_bp"], "filter"); print(o[o.part.isin(["r", "friction", "trading"])][["side", "per", "flt", "part", "n", "days", "avg", "wo_best", "best_share", "day_t"]].round(3).to_string())
    D = []
    for a in (1, -1):
        for l, q in (("all", x[x.side == a]), ("within 0.15R", x[(x.side == a) & (x.scr <= .15)]), ("no 11-25", x[(x.side == a) & (x.date != "2026-11-25")]), ("prereg list out", x[(x.side == a) & ~x.date.isin(lib15.EXCL)])): D += [dict(side=a, lots=l, **diff(q, c)) for c in ("r", "trading", "trading1", "friction", "timing", "half_in", "fee_exit")]
    D = pd.DataFrame(D); D.to_csv(OUT / "a3_trading_change.csv", index=False); print("\n== ARENA minus PRE\n", D.round(3).to_string())
    # arithmetic only: the same friction in basis points put over a wider stop (net move untouched, not a proposal)
    m0, m1 = L.D_bp.median(), L[L.D_bp_q.eq("5") if "D_bp_q" in L else L.D_bp >= L.D_bp.quantile(.8)].D_bp.median(); W = []
    for (sd, per), g in x.groupby(["sd", "per"]):
        for nm, ref in (("PRE long median stop", m0), ("PRE long widest-fifth median", m1)): e = g.friction * (1 - g.D_bp / np.maximum(g.D_bp, ref)); z = lib15.stat(e, g.date); NC[0] += 1; W.append(dict(side=sd, per=per, ref=nm, ref_bp=ref, n=z["n"], days=z["days"], extra=z["avg"], day_t=z["day_t"], friction=g.friction.mean(), net=g.r.mean(), share_friction=e.sum() / g.friction.sum(), share_net=e.sum() / g.r.sum() if g.r.sum() < 0 else np.nan))
    W = pd.DataFrame(W); W.to_csv(OUT / "a3_trading_smallstop.csv", index=False); print("\n== friction that exists only because the stop is tighter than a reference\n", W.round(3).to_string())
    S_ = []
    for (st, per), g in x[x.side == 1].groupby(["setup", "per"]):
        if len(g) >= 40: S_ += [dict(setup=st, per=per, part=c, D_bp=g.D_bp.median(), spr_bp=g.spr_bp.median(), **lib15.stat(g[c], g.date)) for c in ("r", "friction", "trading1")]; NC[0] += 3
    S_ = pd.DataFrame(S_); S_.to_csv(OUT / "a3_trading_setups.csv", index=False); print("setup-periods", len(S_) // 3); print(S_[(S_.part == "friction") & (S_.per == "ARENA")].sort_values("total").head(8)[["setup", "D_bp", "spr_bp", "n", "days", "avg", "wo_best", "day_t", "total"]].round(3).to_string()); print("cells looked at", NC[0])
