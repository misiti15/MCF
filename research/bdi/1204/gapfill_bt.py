"""GAPFILL-1204 2-year backtest, rule frozen in GAPFILL_PREREG.md (sha256 in GAPFILL_PREREG.sha256). Configs 1.
Usage (from the repo root): python research/bdi/1204/gapfill_bt.py. Educational only - not financial advice."""
import hashlib, sys
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]; sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "research" / "history2y"))
assert hashlib.sha256((HERE / "GAPFILL_PREREG.md").read_bytes()).hexdigest() == (HERE / "GAPFILL_PREREG.sha256").read_text().split()[0]
import lib
from mcf.research.gates import lab_trades, summary
COLS = ["symbol", "date", "tod", "close", "gap", "fromOpen", "atr_d", "adv20", "r_short_t1s1", "win_short_t1s1"]
A, B, SPY = [], [], []
ms = lib.months(); assert not set(ms) & set(lib.LOCKED_MONTHS)
for m in ms:
    df = lib.load_month(m, COLS)
    s = df[df.symbol == "SPY"]; SPY.append(s.loc[s.groupby("date").tod.idxmax(), ["date", "fromOpen"]])
    w = (df.adv20 >= 95e6) & (df.tod >= 1330) & (df.tod <= 1500)
    vpc = (1 + df.gap / 100) * (1 + df.fromOpen / 100) - 1
    a = w & (df.gap <= -3.0) & (vpc >= -0.005)
    ta = lab_trades(df, a.to_numpy(), "short", "t1s1"); A.append(ta)
    tb = lab_trades(df, w.to_numpy(), "short", "t1s1"); B.append(tb)
    print(m, len(ta), len(tb), flush=True); del df
A = pd.concat(A, ignore_index=True); B = pd.concat(B, ignore_index=True); SPY = pd.concat(SPY).set_index("date").fromOpen
key = lambda x: x.symbol.astype(str) + "|" + x.date.astype(str)
B = B[~key(B).isin(set(key(A)))]          # "other" shorts = same window/universe, symbol-days not in A
for X in (A, B):
    X["date"] = X.date.astype(str); X["split"] = np.where(X.date <= "2025-12-31", "TRAIN", np.where(X.date <= "2026-10-05", "VALID", "LATE"))
    X["spy"] = X.date.map({str(k): v for k, v in SPY.items()}); X["month"] = X.date.str[:7]
out = []
def p(*a): out.append(" ".join(str(x) for x in a)); print(*a)
S = summary(A); g = A.groupby("date").r.sum(); bshare = g.max() / g[g > 0].sum() if (g > 0).any() else np.nan
mo = A.groupby("month").r.mean(); posm = (mo > 0).mean()
up, dn = A[A.spy > 0].r.mean(), A[A.spy <= 0].r.mean()
p(f"GAPFILL-1204 pooled open months: {S}; best-day share of positive-day R {bshare:.2f}; positive months {posm:.0%} ({(mo > 0).sum()}/{len(mo)})")
p(f"SPY up sessions n {int((A.spy > 0).sum())} avg {up:+.4f}; down n {int((A.spy <= 0).sum())} avg {dn:+.4f}")
p(f"other shorts same window: n {len(B)} avg {B.r.mean():+.4f}; excess {S.get('exp_r', np.nan) - B.r.mean():+.4f}")
for sp in ("TRAIN", "VALID", "LATE"):
    x = A[A.split == sp]; p(sp, summary(x) if len(x) else {"n": 0}, f"| others avg {B[B.split == sp].r.mean():+.4f}")
p("by month: " + "; ".join(f"{k} n{int(v['size'])} {v['mean']:+.3f}" for k, v in A.groupby("month").r.agg(["size", "mean"]).iterrows()))
v = summary(A[A.split == "VALID"])
ok = (S["n"] >= 100 and S["exp_r"] > 0 and (S["t"] or 0) >= 1.35 and posm >= 0.54 and S["ex_best_day"] > 0 and bshare < 0.5
      and up > 0 and dn > 0 and v.get("exp_r", -1) > 0 and S["exp_r"] - B.r.mean() > 0)
p(f"PASS {ok} (configs 1, BAR90 t >= 1.35)")
p("Educational only - not financial advice.")
(HERE / "gapfill_bt_out.txt").write_text("\n".join(out) + "\n")
