"""PMTURN-1209 2-year backtest (PMTURN-LAGGARD-LONG), rules frozen in PMTURN_PREREG.md (sha256 checked; committed 6830fbc169 before
scoring). Configs 1. Harness = research/bdi/1208/idxlow_bt.py (same lab frames, lab_trades, splits). Usage (from the repo root):
python research/bdi/1209/pmturn_bt.py. Educational only - not financial advice."""
import hashlib, sys
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent; ROOT = Path("/home/user/MCF"); sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "research" / "history2y"))
assert hashlib.sha256((HERE / "PMTURN_PREREG.md").read_bytes()).hexdigest() == (HERE / "PMTURN_PREREG.sha256").read_text().split()[0]
import lib
from mcf.research.gates import lab_trades, summary
COLS = ["symbol", "date", "tod", "close", "fromOpen", "dist_lod_atr", "atr_d", "adv20", "r_long_t1s1", "win_long_t1s1"]
A, C, SPY = [], [], []
ms = lib.months(); assert not set(ms) & set(lib.LOCKED_MONTHS)
for m in ms:
    df = lib.load_month(m, COLS, context=True)
    df = df[df.date.astype(str) < "2026-12-09"]
    if not len(df): continue
    ctx = df[["date", "tod", "spy_fo"]].drop_duplicates(["date", "tod"]).sort_values(["date", "tod"])
    ctx = ctx[ctx.tod >= 950].copy()
    ctx["a950"] = ctx.date.map(ctx[ctx.tod == 950].set_index("date").spy_fo)
    ctx["runmin"] = ctx.groupby("date").spy_fo.cummin()
    ctx["lowtod"] = ctx.tod.where(ctx.spy_fo <= ctx.runmin); ctx["lowtod"] = ctx.groupby("date").lowtod.ffill()
    w = (ctx.tod >= 1430) & (ctx.tod <= 1515)
    ctx["T"] = (w & (ctx.lowtod >= 1400) & (ctx.runmin <= ctx.a950 - 0.40) & (ctx.spy_fo >= ctx.runmin + 0.20) & (ctx.spy_fo <= ctx.runmin + 0.50))
    ctx["N"] = w & ~ctx["T"]
    s = df[df.symbol == "SPY"].sort_values(["date", "tod"]); SPY.append(s.groupby("date").agg(spy_oc=("fromOpen", "last")))
    df = df.merge(ctx[["date", "tod", "T", "N"]], on=["date", "tod"], how="left")
    df["T"] = df["T"].fillna(False).astype(bool); df["N"] = df["N"].fillna(False).astype(bool)
    trig = ((df.adv20 >= 95e6) & (df.atr_d > 0) & ~df.symbol.isin(["SPY", "QQQ", "IWM"]) & (df.tod >= 1430) & (df.tod <= 1515)
            & (df.fromOpen <= -1.50) & (df.fromOpen - df.spy_fo <= -1.00) & (df.dist_lod_atr <= 0.50))
    A.append(lab_trades(df, (trig & df["T"]).to_numpy(), "long", "t1s1")); C.append(lab_trades(df, (trig & df["N"]).to_numpy(), "long", "t1s1"))
    print(m, int(ctx["T"].sum()), ctx[ctx["T"]].date.nunique(), len(A[-1]), len(C[-1]), flush=True); del df
A, C = (pd.concat(x, ignore_index=True) for x in (A, C)); SPY = pd.concat(SPY); SPY.index = SPY.index.astype(str)
for X in (A, C):
    X["date"] = X.date.astype(str); X["split"] = np.where(X.date <= "2025-12-31", "TRAIN", np.where(X.date <= "2026-10-05", "VALID", "LATE"))
    X["oc"] = X.date.map(SPY.spy_oc); X["month"] = X.date.str[:7]
out = []
def p(*a): out.append(" ".join(str(x) for x in a)); print(*a)
def dayt(x):
    g = x.groupby("date").r.mean()
    return float(g.mean() / (g.std(ddof=1) / np.sqrt(len(g)))) if len(g) > 2 else np.nan
p("== PMTURN-LAGGARD-LONG: long laggards while SPY turns >= 0.20% off a fresh afternoon low (T); control = same trigger, no turn (N)")
S = summary(A); g = A.groupby("date").r.sum(); bshare = g.max() / g[g > 0].sum() if (g > 0).any() else np.nan
mo = A.groupby("month").r.mean(); posm = (mo > 0).mean(); up, dn = A[A.oc > 0].r.mean(), A[A.oc <= 0].r.mean()
p("pooled", S); p("control", summary(C))
p(f"sessions {A.date.nunique()}; best-day share {bshare:.2f}; positive months {posm:.0%} ({(mo > 0).sum()}/{len(mo)}); day t {dayt(A):+.2f}")
g2 = g.sort_values(ascending=False); p(f"avg R w/o top-2 days {A[~A.date.isin(g2.index[:2])].r.mean():+.4f}")
p(f"SPY up-close n {int((A.oc > 0).sum())} avg {up:+.4f}; down-close n {int((A.oc <= 0).sum())} avg {dn:+.4f}")
ex = {}
for sp in ("TRAIN", "VALID", "LATE"):
    x = A[A.split == sp]; c = C[C.split == sp]; ex[sp] = x.r.mean() - c.r.mean() if len(x) else np.nan
    p(sp, summary(x) if len(x) else {"n": 0}, f"| control n {len(c)} avg {c.r.mean():+.4f} | excess {ex[sp]:+.4f}")
p("top days: " + "; ".join(f"{k} {v:+.2f}R" for k, v in g2.head(5).items()))
p("worst days: " + "; ".join(f"{k} {v:+.2f}R" for k, v in g2.tail(3).items()))
tr, va = summary(A[A.split == "TRAIN"]), summary(A[A.split == "VALID"])
ok = (S["n"] >= 100 and S["exp_r"] > 0 and dayt(A) >= 1.61 and posm >= 0.54 and S["ex_best_day"] > 0 and bshare < 0.5 and up > 0 and dn > 0
      and tr.get("exp_r", -1) > 0 and va.get("exp_r", -1) > 0 and ex["TRAIN"] > 0 and ex["VALID"] > 0)
p(f"PMTURN-LAGGARD-LONG PASS {ok} (configs 1, lineage N 5, BAR90 t >= 1.61)")
p("Educational only - not financial advice.")
(HERE / "pmturn_bt_out.txt").write_text("\n".join(out) + "\n")
