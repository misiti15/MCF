"""IDXLOW-1208 2-year backtest (L24 short lead + IDXLOW-DIP-LONG idea), rules frozen in IDXLOW_PREREG.md (sha256 checked). Configs 2.
Usage (from the repo root): python research/bdi/1208/idxlow_bt.py. Educational only - not financial advice."""
import hashlib, sys
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent; ROOT = Path("/home/user/MCF"); sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "research" / "history2y"))
assert hashlib.sha256((HERE / "IDXLOW_PREREG.md").read_bytes()).hexdigest() == (HERE / "IDXLOW_PREREG.sha256").read_text().split()[0]
import lib
from mcf.research.gates import lab_trades, summary
COLS = ["symbol", "date", "tod", "close", "fromOpen", "dist_lod_atr", "atr_d", "adv20",
        "r_short_t1s1", "win_short_t1s1", "r_long_t1s1", "win_long_t1s1"]
AS, BS, AL, CL, SPY = [], [], [], [], []
ms = lib.months(); assert not set(ms) & set(lib.LOCKED_MONTHS)
for m in ms:
    df = lib.load_month(m, COLS, context=True)
    df = df[df.date.astype(str) < "2026-12-08"]
    if not len(df): continue
    ctx = df[["date", "tod", "spy_fo"]].drop_duplicates(["date", "tod"]).sort_values(["date", "tod"])
    ctx = ctx[ctx.tod >= 950]
    ctx["a950"] = ctx.date.map(ctx[ctx.tod == 950].set_index("date").spy_fo)
    ctx["runmin"] = ctx.groupby("date").spy_fo.cummin()
    w = (ctx.tod >= 1030) & (ctx.tod <= 1130)
    ctx["Q"] = w & (ctx.spy_fo <= ctx.a950 - 0.40) & (ctx.spy_fo <= ctx.runmin + 0.05)
    ctx["N"] = w & (ctx.spy_fo >= ctx.runmin + 0.15)
    s = df[df.symbol == "SPY"].sort_values(["date", "tod"]); SPY.append(s.groupby("date").agg(spy_oc=("fromOpen", "last")))
    df = df.merge(ctx[["date", "tod", "Q", "N"]], on=["date", "tod"], how="left")
    df["Q"] = df.Q.fillna(False).astype(bool); df["N"] = df.N.fillna(False).astype(bool)
    trig = ((df.adv20 >= 95e6) & (df.atr_d > 0) & ~df.symbol.isin(["SPY", "QQQ", "IWM"]) & (df.tod >= 1030) & (df.tod <= 1130)
            & (df.fromOpen <= -0.50) & (df.dist_lod_atr <= 0.15))
    a = (trig & df.Q).to_numpy(); n = (trig & df.N).to_numpy()
    AS.append(lab_trades(df, a, "short", "t1s1")); BS.append(lab_trades(df, n, "short", "t1s1"))
    AL.append(lab_trades(df, a, "long", "t1s1")); CL.append(lab_trades(df, n, "long", "t1s1"))
    print(m, int(ctx.Q.sum()), len(AS[-1]), len(BS[-1]), flush=True); del df
AS, BS, AL, CL = (pd.concat(x, ignore_index=True) for x in (AS, BS, AL, CL)); SPY = pd.concat(SPY); SPY.index = SPY.index.astype(str)
for X in (AS, BS, AL, CL):
    X["date"] = X.date.astype(str); X["split"] = np.where(X.date <= "2025-12-31", "TRAIN", np.where(X.date <= "2026-10-05", "VALID", "LATE"))
    X["oc"] = X.date.map(SPY.spy_oc); X["month"] = X.date.str[:7]
out = []
def p(*a): out.append(" ".join(str(x) for x in a)); print(*a)
def dayt(x, ref=0.0):
    g = x.groupby("date").r.mean() - ref
    return float(g.mean() / (g.std(ddof=1) / np.sqrt(len(g)))) if len(g) > 2 else np.nan
p("== L24 (short side): A = shorts at stock low while SPY at its low (Q); B = same trigger, SPY >= 0.15% off its low (N)")
SA, SB = summary(AS), summary(BS); p("A", SA); p("B", SB)
exs = {sp: AS[AS.split == sp].r.mean() - BS[BS.split == sp].r.mean() for sp in ("TRAIN", "VALID", "LATE")}
for sp in ("TRAIN", "VALID", "LATE"):
    p(sp, "A", summary(AS[AS.split == sp]) if (AS.split == sp).any() else {"n": 0}, f"| B n {(BS.split == sp).sum()} avg {BS[BS.split == sp].r.mean():+.4f} | excess {exs[sp]:+.4f}")
gA = AS.groupby("date").r.sum(); neg = gA[gA < 0]; wshare = float(neg.min() / neg.sum()) if len(neg) else np.nan
tA = dayt(AS, BS.r.mean()); exl = AS.r.mean() - BS.r.mean()
p(f"sessions {AS.date.nunique()}; excess pooled {exl:+.4f}; day t (A - pooled B) {tA:+.2f}; worst-session share of A's negative R {wshare:.2f}")
p("A by SPY close: up n {} {:+.4f} / down n {} {:+.4f}".format(int((AS.oc > 0).sum()), AS[AS.oc > 0].r.mean(), int((AS.oc <= 0).sum()), AS[AS.oc <= 0].r.mean()))
ok24 = (SA["n"] >= 300 and AS.date.nunique() >= 30 and SA["exp_r"] < 0 and exl <= -0.05 and exs["TRAIN"] <= 0 and exs["VALID"] <= 0
        and tA <= -1.35 and wshare < 0.5)
p(f"L24 PASS {ok24} (configs 2 total)")
p("")
p("== IDXLOW-DIP-LONG: long the same Q bars; control = same trigger on N bars")
S = summary(AL); g = AL.groupby("date").r.sum(); bshare = g.max() / g[g > 0].sum() if (g > 0).any() else np.nan
mo = AL.groupby("month").r.mean(); posm = (mo > 0).mean(); up, dn = AL[AL.oc > 0].r.mean(), AL[AL.oc <= 0].r.mean()
p("pooled", S); p("control", summary(CL))
p(f"best-day share {bshare:.2f}; positive months {posm:.0%} ({(mo > 0).sum()}/{len(mo)}); sessions {AL.date.nunique()}; day t {dayt(AL):+.2f}")
g2 = g.sort_values(ascending=False); p(f"avg R w/o top-2 days {AL[~AL.date.isin(g2.index[:2])].r.mean():+.4f}")
p(f"SPY up-close n {int((AL.oc > 0).sum())} avg {up:+.4f}; down-close n {int((AL.oc <= 0).sum())} avg {dn:+.4f}")
exl2 = {}
for sp in ("TRAIN", "VALID", "LATE"):
    x = AL[AL.split == sp]; c = CL[CL.split == sp]; exl2[sp] = x.r.mean() - c.r.mean() if len(x) else np.nan
    p(sp, summary(x) if len(x) else {"n": 0}, f"| control n {len(c)} avg {c.r.mean():+.4f} | excess {exl2[sp]:+.4f}")
p("top days: " + "; ".join(f"{k} {v:+.2f}R" for k, v in g2.head(5).items()))
tr, va = summary(AL[AL.split == "TRAIN"]), summary(AL[AL.split == "VALID"])
okL = (S["n"] >= 100 and S["exp_r"] > 0 and dayt(AL) >= 1.35 and posm >= 0.54 and S["ex_best_day"] > 0 and bshare < 0.5 and up > 0 and dn > 0
       and tr.get("exp_r", -1) > 0 and va.get("exp_r", -1) > 0 and exl2["TRAIN"] > 0 and exl2["VALID"] > 0)
p(f"IDXLOW-DIP-LONG PASS {okL} (configs 2 total, BAR90 t >= 1.35)")
p("Educational only - not financial advice.")
(HERE / "idxlow_bt_out.txt").write_text("\n".join(out) + "\n")
