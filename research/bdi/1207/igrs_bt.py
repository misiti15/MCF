"""IGRS-1207 2-year backtest, rule frozen in IGRS_PREREG.md (sha256 in IGRS_PREREG.sha256). Configs 1.
Usage (from the repo root): python research/bdi/1207/igrs_bt.py. Educational only - not financial advice."""
import hashlib, sys
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent; ROOT = Path("/home/user/MCF"); sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "research" / "history2y"))
assert hashlib.sha256((HERE / "IGRS_PREREG.md").read_bytes()).hexdigest() == (HERE / "IGRS_PREREG.sha256").read_text().split()[0]
import lib
from mcf.research.gates import lab_trades, summary
COLS = ["symbol", "date", "tod", "close", "gap", "fromOpen", "atr_d", "adv20", "r_short_t1s1", "win_short_t1s1"]
A, C, SPY = [], [], []
ms = lib.months(); assert not set(ms) & set(lib.LOCKED_MONTHS)
for m in ms:
    df = lib.load_month(m, COLS)
    s = df[df.symbol == "SPY"].sort_values(["date", "tod"])
    SPY.append(s.groupby("date").agg(spy_gap=("gap", "first"), spy_oc=("fromOpen", "last")))
    sg = s.groupby("date").gap.first(); dg = df.date.map(sg)
    base = (df.adv20 >= 95e6) & (df.tod == 950) & ~df.symbol.isin(["SPY", "QQQ", "IWM"]) & (df.gap >= 1.0) & (df.fromOpen < 0)
    ta = lab_trades(df, (base & (dg <= -0.40)).to_numpy(), "short", "t1s1"); A.append(ta)
    tc = lab_trades(df, (base & (dg > -0.40)).to_numpy(), "short", "t1s1"); C.append(tc)
    print(m, len(ta), len(tc), flush=True); del df
A = pd.concat(A, ignore_index=True); C = pd.concat(C, ignore_index=True); SPY = pd.concat(SPY); SPY.index = SPY.index.astype(str)
for X in (A, C):
    X["date"] = X.date.astype(str); X["split"] = np.where(X.date <= "2025-12-31", "TRAIN", np.where(X.date <= "2026-10-05", "VALID", "LATE"))
    X["oc"] = X.date.map(SPY.spy_oc); X["month"] = X.date.str[:7]
out = []
def p(*a): out.append(" ".join(str(x) for x in a)); print(*a)
nd = int((SPY.spy_gap <= -0.40).sum()); p(f"SPY gap-down (<= -0.40%) sessions in open months: {nd} of {len(SPY)}")
S = summary(A); g = A.groupby("date").r.sum(); bshare = g.max() / g[g > 0].sum() if (g > 0).any() else np.nan
mo = A.groupby("month").r.mean(); posm = (mo > 0).mean()
up, dn = A[A.oc > 0].r.mean(), A[A.oc <= 0].r.mean()
p(f"IGRS-1207 pooled open months: {S}")
p(f"best-day share of positive-day R {bshare:.2f}; positive months {posm:.0%} ({(mo > 0).sum()}/{len(mo)}); sessions with a trade {A.date.nunique()}")
p(f"SPY up-close sessions n {int((A.oc > 0).sum())} avg {up:+.4f}; down-close n {int((A.oc <= 0).sum())} avg {dn:+.4f}")
p(f"control (same stock rule, SPY gap > -0.40%): {summary(C)}")
ex = {}
for sp in ("TRAIN", "VALID", "LATE"):
    x = A[A.split == sp]; c = C[C.split == sp]; ex[sp] = (x.r.mean() - c.r.mean()) if len(x) else np.nan
    p(sp, summary(x) if len(x) else {"n": 0}, f"| control n {len(c)} avg {c.r.mean():+.4f} | excess {ex[sp]:+.4f}")
p("by month: " + "; ".join(f"{k} n{int(v['size'])} {v['mean']:+.3f}" for k, v in A.groupby("month").r.agg(["size", "mean"]).iterrows()))
p("top days: " + "; ".join(f"{k} {v:+.2f}R" for k, v in g.sort_values(ascending=False).head(5).items()))
tr, va = summary(A[A.split == "TRAIN"]), summary(A[A.split == "VALID"])
ok = (S["n"] >= 100 and S["exp_r"] > 0 and (S["t"] or 0) >= 1.35 and posm >= 0.54 and S["ex_best_day"] > 0 and bshare < 0.5
      and up > 0 and dn > 0 and tr.get("exp_r", -1) > 0 and va.get("exp_r", -1) > 0 and ex["TRAIN"] > 0 and ex["VALID"] > 0)
p(f"PASS {ok} (configs 1, BAR90 t >= 1.35)")
p("Educational only - not financial advice.")
(HERE / "igrs_bt_out.txt").write_text("\n".join(out) + "\n")
