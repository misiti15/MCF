"""Analyst 2, LIVE check (description only, after the fact; no gate or switch proposed, rule 26). Live trades of all testing accounts
(run_id 1 'paper', no Graveyard, no shadow), LR8 R (cost_r_lr8), the same signal in several accounts counted once, 2026-10-06..12-23, the half day 11-27 out.
Gap = 09:30 open / prior close - 1 from cand*.parquet (|gap| >= 4%, price >= $5, >= $20M a day); a name absent there = not gapping.
gap5 = |gap| >= 5%; 4-5% kept apart; no-gap = absent. Common stocks only (the study's own name filter), funds shown as one line.
relvol = first-15-minute volume / 20-session mean (day*/<day>.npz); a common stock with a gap >= 5% absent there had relvol < 3 (the build keeps all >= 3).
Gaps whose raw and adjusted moves differ by > 1.5% (spin-off, split) are left out of every group.
vs_nogap = trade R minus the mean R of no-gap common-stock trades on the SAME day, SAME side (and same clock half, before / from 10:30, in vs_nogap_clock);
vs_setup = trade R minus the same setup's own mean R on no-gap common stocks in the window (setups with >= 10 such trades). Day statistics: one value per day.
Usage: EG_DATA=<dir> python an2_live.py   (journal copies in $EG_DATA/live). Educational only - not financial advice."""
import glob, json, os, sqlite3, sys
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parents[3])]
from s2_intraday import common  # noqa: E402
from mcf.config import load_config  # noqa: E402
from mcf.costs import cost_r_lr8  # noqa: E402
from mcf.research.shadow_calib import BRANCHES  # noqa: E402
D = os.environ["EG_DATA"]; LO, HI, HALF = "2026-10-06", "2026-12-23", {"2026-11-27"}; info = {}; P = []
for a, br in BRANCHES.items():
    if a == "graveyard": continue
    con = sqlite3.connect(f"file:{D}/live/{br}.db?mode=ro", uri=True)
    x = pd.read_sql("SELECT t.id, strategy, symbol, side, date, signal_time, entry_time, exit_time, entry, stop, target, exit, exit_reason, shares, pnl, pnl_adj, r_multiple, t.meta"
                    " FROM trades t JOIN runs r ON r.id=t.run_id WHERE t.run_id=1 AND r.kind='paper' AND exit_time IS NOT NULL", con); con.close(); x["acct"] = a; P.append(x)
T = pd.concat(P, ignore_index=True)
et = pd.to_datetime(T.entry_time, utc=True, format="mixed").dt.tz_convert("America/New_York"); T["date"] = et.dt.strftime("%Y-%m-%d"); T["mins"] = et.dt.hour * 60 + et.dt.minute
T = T[T.date.between(LO, HI) & ~T.date.isin(HALF)].reset_index(drop=True); T["r"] = cost_r_lr8(T, load_config()).astype(float)
info.update(trades=len(T), no_R=int(T.r.isna().sum()), no_signal_time=int(T.signal_time.isna().sum()))
T["sig"] = pd.to_datetime(T.signal_time, utc=True, format="mixed").dt.strftime("%H:%M"); T["sig"] = T.sig.fillna(et.dt.strftime("%H:%M"))
T = T[T.r.notna()]; T = T.assign(copies=T.groupby(["strategy", "symbol", "date", "sig", "side"]).r.transform("size")).drop_duplicates(["strategy", "symbol", "date", "sig", "side"])
info["deduped"] = len(T)
A = pd.read_parquet(D + "/assets.parquet").drop_duplicates("symbol").set_index("symbol")
C = pd.concat([pd.read_parquet(f"{D}/cand{x}.parquet") for x in ("", "_dead", "_fix")]).drop_duplicates(["day", "sym"])
G = C.set_index(["day", "sym"]).gap; S = pd.read_parquet(D + "/signals.parquet").drop_duplicates(["day", "sym"]).set_index(["day", "sym"])
N = pd.read_parquet(D + "/earn.parquet").drop_duplicates(["day", "sym"]).set_index(["day", "sym"]).earn
k = pd.MultiIndex.from_arrays([T.date, T.symbol]); T["gap"] = G.reindex(k).to_numpy()
V = {}
for f in glob.glob(D + "/day*/2026-1[012]-*.npz"):
    z = np.load(f); V.update({(os.path.basename(f)[:-4], y): v for y, v in zip(z["sym"], z["rv15"])})
T["rv"] = [V.get(x, np.nan) for x in k]; info["days_without_bars"] = sorted(set(T.date) - {d for d, _ in V})
M = C.set_index(["day", "sym"]); T["adj"] = ((M.ro / M.rpc - 1 - M.gap).abs() > .015).reindex(k).to_numpy() == True  # noqa: E712
info["adj_dropped"] = int(T.adj.sum()); T["hold"] = S.hold.reindex(k).to_numpy() == True  # noqa: E712
T["earn"] = N.reindex(k).to_numpy()
syms = pd.DataFrame({"sym": T.symbol.unique()}); syms["day"] = HI; syms["name"] = syms.sym.map(A["name"]).fillna(""); syms["exchange"] = syms.sym.map(A.exchange).fillna("")
T["stock"] = T.symbol.map({e.sym: common(e) for _, e in syms.iterrows()})
g5 = T.gap.abs() >= .05; T["grp"] = np.where(g5, "gap5", np.where(T.gap.notna(), "gap4-5", "nogap")); T["rel"] = np.where(T.side == np.sign(T.gap), "with", "against"); T["late"] = T.mins >= 630
T["rvc"] = np.where(T.rv >= 5, ">=5", np.where(T.rv >= 3, "3-5", "<3"))
T = T[~T.adj]; K = T[T.stock]; Z = K[K.grp == "nogap"]
def vs(k):
    b = Z.groupby(k).r.mean(); return K.r - b.reindex(pd.MultiIndex.from_frame(K[k])).to_numpy()
K = K.assign(v1=vs(["date", "side"]), v2=vs(["date", "side", "late"]))
b = Z.groupby("strategy").r.agg(["mean", "size"]); K["v3"] = K.r - K.strategy.map(b["mean"][b["size"] >= 10])
def t_(d): return d.mean() / (d.std(ddof=1) / np.sqrt(len(d))) if len(d) > 2 else np.nan
def st(g):
    if not len(g): return dict(n=0)
    d = g.groupby("date").r.agg(["sum", "mean"]); o = d["sum"].sort_values(ascending=False).index; tot = d["sum"].sum(); q = dict(n=len(g), sym_days=len(g.groupby(["date", "symbol"])), setups=g.strategy.nunique(),
        days=len(d), avg_R=g.r.mean(), avg_wo_best_day=g[g.date != o[0]].r.mean(), avg_wo_top2=g[~g.date.isin(o[:2])].r.mean(), total_R=tot, best_day=o[0], best_share=d["sum"].max() / tot if tot > 0 else np.nan,
        day_mean=d["mean"].mean(), day_t=t_(d["mean"]), win=(g.r > 0).mean())
    for c, n in (("v1", "vs_nogap"), ("v2", "vs_nogap_clock"), ("v3", "vs_setup")):
        if c in g:
            h = g[g[c].notna()]; m = h.groupby("date")[c].mean(); q.update({n: h[c].mean(), n + "_day": m.mean(), n + "_t": t_(m), n + "_n": len(h)})
    return q
R = []; add = lambda s, c, g: R.append(dict(sample=s, cut=c, **st(g)))
Q = K[K.grp == "gap5"]; w, a, e, l, hi = Q.rel == "with", Q.rel == "against", ~Q.late, Q.late, Q.rvc == ">=5"
for n, m in (("all", w | a), ("with", w), ("against", a), ("long", Q.side > 0), ("short", Q.side < 0), ("gap up", Q.gap > 0), ("gap down", Q.gap < 0), ("before 10:30", e), ("from 10:30", l), ("relvol>=5", hi), ("relvol<5", ~hi),
             ("with, before 10:30", w & e), ("with, from 10:30", w & l), ("against, before 10:30", a & e), ("against, from 10:30", a & l),
             ("with, relvol>=5", w & hi), ("with, relvol<5", w & ~hi), ("against, relvol>=5", a & hi), ("against, relvol<5", a & ~hi),
             ("with, before 10:30, relvol>=5", w & e & hi), ("with, before 10:30, relvol<5", w & e & ~hi), ("with, from 10:30, relvol>=5", w & l & hi), ("with, from 10:30, relvol<5", w & l & ~hi),
             ("against, before 10:30, relvol>=5", a & e & hi), ("against, before 10:30, relvol<5", a & e & ~hi), ("against, from 10:30, relvol>=5", a & l & hi), ("against, from 10:30, relvol<5", a & l & ~hi),
             ("with, long (gap up)", w & (Q.side > 0)), ("with, short (gap down)", w & (Q.side < 0)), ("against, short (gap up)", a & (Q.side < 0)), ("against, long (gap down)", a & (Q.side > 0)),
             ("with, gap 5-10%", w & (Q.gap.abs() < .1)), ("with, gap >=10%", w & (Q.gap.abs() >= .1)), ("against, gap 5-10%", a & (Q.gap.abs() < .1)), ("against, gap >=10%", a & (Q.gap.abs() >= .1)),
             ("V1-like: held at 10:00, relvol>=5, with, entered from 10:00", w & hi & Q.hold & (Q.mins >= 600)), ("same events, against, from 10:00", a & hi & Q.hold & (Q.mins >= 600)),
             ("earnings reaction (study label)", Q.earn == "earnings")): add("gap5", n, Q[m])
for n, m in (("all", Z.r.notna()), ("long", Z.side > 0), ("short", Z.side < 0), ("before 10:30", ~Z.late), ("from 10:30", Z.late)): add("no gap", n, Z[m])
for n, m in (("with", K.rel == "with"), ("against", K.rel == "against")): add("gap 4-5%", n, K[(K.grp == "gap4-5") & m]); add("funds, gap5", n, T[~T.stock & (T.grp == "gap5") & (T.rel == n)])
for p, x, y in (("10-06..11-11 (before LR8 / halt / D-F)", LO, "2026-11-11"), ("11-12..11-16 (LR8, halt)", "2026-11-12", "2026-11-16"), ("11-17..12-01 (half-size; burst brake 11-23)", "2026-11-17", "2026-12-01"), ("12-02..12-23 (ARENA)", "2026-12-02", HI)):
    for n in ("with", "against"): add("gap5 " + p, n, Q[(Q.rel == n) & Q.date.between(x, y)])
    add("no gap " + p, "all", Z[Z.date.between(x, y)])
j = Q.groupby(["date", "rel"]).r.mean().unstack().dropna(); d = j["with"] - j["against"]; R.append(dict(sample="gap5", cut="with minus against, same day (day values)", days=len(d), day_mean=d.mean(), day_t=t_(d), avg_wo_best_day=d.sort_values()[:-1].mean()))
R = pd.DataFrame(R); R.insert(0, "label", "Live"); R.round(4).to_csv(HERE.parent / "results/live_gap.csv", index=False)
info.update(sessions=T.date.nunique(), fund_trades=int((~T.stock).sum()), groups=K.grp.value_counts().to_dict(), gap5_no_relvol_on_file=int(Q.rv.isna().sum()), gap5_rv=Q.rvc.value_counts().to_dict(), earn=Q.earn.fillna("not labelled").value_counts().to_dict(),
            nogap_entry_below5=int((Z.entry < 5).sum()), gap_events=int(((C.day >= LO) & (C.gap.abs() >= .05)).sum()), top_setups=Q.strategy.value_counts().head(5).to_dict(), top_syms=Q.groupby(["symbol", "date"]).r.agg(["size", "sum"]).sort_values("sum").iloc[[0, 1, 2, -3, -2, -1]].reset_index().values.tolist())
print(json.dumps(info, default=str)); pd.set_option("display.width", 330, "display.max_columns", 40, "display.max_colwidth", 60); print(R.drop(columns=["label"]).round(3).to_string(index=False))
