"""ROUND 6 shared helpers: costs, trade selection, pass-bar statistics, deflated Sharpe.

Cost (bps of price, per round trip), on top of the quoted spread that every trade pays explicitly (long: buy the ask of
the execution quote, sell the bid of the exit quote; short the reverse):
  LIVE-L is cost_R = a / w + b (research/primshorts_1126/cells_live.json, market/time exits): a = "spread / fees part"
  in bps of price, b x w = volatility-scaled slippage. Without double-counting the spread we drop a (the spread is
  paid at the real quotes instead) and keep
     b x w                       (b by price bucket, market exit cell; w = notional stop width, below)
   + 1 bp entry cushion + max(1 bp, $0.01) market exit       (LR8 explicit non-spread items)
   + fees: 0.206 bp SEC + ($0.000195 TAF + $0.0001 CAT) per share
   + 1.2 bp borrow on shorts (research convention)
  w (R unit) = max(10 bps, 2 x sigma_h), sigma_h = in-day trailing 30-minute std of 1-minute mid returns x sqrt(h)
  (minutes <= decision). R = net bps / w. Brackets use their own stop width as w.
Secondary (information): "spread + LR8" = the same without the b x w term.
Educational only - not financial advice."""
import json, math
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[3]
CELLS = json.load(open(ROOT / "research/primshorts_1126/cells_live.json"))
PB = [5, 10, 20, 50, 100, 1e12]; PBL = ["5-10", "10-20", "20-50", "50-100", "100+"]
HOLDS = (5, 15, 30, 60)


def bterm(px):
    i = np.clip(np.searchsorted(PB, np.asarray(px, float), side="right") - 1, 0, 4)
    return np.array([CELLS.get(f"{PBL[k]}|market", CELLS["*|market"])[1] for k in i])


def nonspread(px, w, side):
    px = np.asarray(px, float)
    fixed = 1.0 + np.maximum(1.0, 0.01 / px * 1e4) + 0.206 + (0.000195 + 0.0001) / px * 1e4
    return fixed + bterm(px) * w + np.where(np.asarray(side) < 0, 1.2, 0.0)


def width(sig1, h):
    return np.maximum(10.0, 2.0 * np.nan_to_num(sig1, nan=5.0) * math.sqrt(h))


def select(df, score, thr, h, sides=(1, -1), max_per_min=None):
    """signal: long when score >= thr, short when score <= -thr; one open position per symbol (hold h minutes,
    no overlap); returns trade table with gross / spread / cost / net (bps) and R."""
    d = df.assign(_s=score)
    side = np.where(d._s >= thr, 1, np.where(d._s <= -thr, -1, 0))
    side = np.where(np.isin(side, sides), side, 0)
    d = d.assign(side=side)
    d = d[(d.side != 0) & np.isfinite(d[f"g{h}"]) & np.isfinite(d[f"L{h}"]) & np.isfinite(d[f"S{h}"])]
    if max_per_min:
        d = d.assign(_a=d._s.abs()).sort_values(["date", "m", "_a"], ascending=[True, True, False])
        d = d.groupby(["date", "m"], sort=False).head(max_per_min)
    d = d.sort_values(["date", "sym", "m"])
    keep = np.zeros(len(d), bool); last = {}
    dd, ss, mm = d.date.to_numpy(), d.sym.to_numpy(), d.m.to_numpy()
    for i in range(len(d)):
        k = (dd[i], ss[i])
        if mm[i] >= last.get(k, -10 ** 9):
            keep[i] = True; last[k] = mm[i] + h
    return trades(d[keep], h)


def trades(d, h):
    s = d.side.to_numpy()
    g = s * d[f"g{h}"].to_numpy()
    paid = np.where(s > 0, d[f"L{h}"].to_numpy(), d[f"S{h}"].to_numpy())
    w = width(d.sig1.to_numpy(), h)
    c = nonspread(d.px.to_numpy(), w, s)
    T = pd.DataFrame({"date": d.date.to_numpy(), "sym": d.sym.to_numpy(), "m": d.m.to_numpy(), "side": s,
                      "daytype": d.daytype.to_numpy(), "gross": g, "spread": g - paid, "cost": c,
                      "net": paid - c, "net_lr8": paid - (c - bterm(d.px.to_numpy()) * w), "w": w})
    T["R"] = T.net / T.w
    return T


def dstats(T, all_days, col="R"):
    out = {"n": int(len(T)), "days": int(len(all_days))}
    if len(T) < 5:
        return out
    r = T[col].to_numpy(float)
    ds = T.groupby("date")[col].sum().reindex(sorted(all_days)).fillna(0.0)
    di = pd.to_datetime(ds.index)
    wk = ds.groupby(di.to_period("W")).sum(); mo = ds.groupby(di.to_period("M")).sum()
    tot = ds.sum(); sd = ds.std(ddof=1)
    out.update(r=float(r.mean()), t=float(ds.mean() / (sd / math.sqrt(len(ds)))) if sd > 0 else float("nan"),
               gross_bps=float(T.gross.mean()), spread_bps=float(T.spread.mean()), cost_bps=float(T.cost.mean()),
               net_bps=float(T.net.mean()), net_lr8_bps=float(T.net_lr8.mean()), w_bps=float(T.w.mean()),
               tpd=float(len(T) / len(ds)), green_days=float((ds > 0).mean()), green_weeks=float((wk > 0).mean()),
               pos_months=float((mo > 0).mean()), sharpe=float(ds.mean() / sd * math.sqrt(252)) if sd > 0 else float("nan"),
               best_share=float(ds.max() / tot) if tot > 0 else None,
               long_share=float((T.side > 0).mean()),
               r_L=float(T.loc[T.side > 0, col].mean()) if (T.side > 0).any() else None,
               r_S=float(T.loc[T.side < 0, col].mean()) if (T.side < 0).any() else None,
               win=float((r > 0).mean()), weeks=int(len(wk)), months=int(len(mo)))
    bd = ds.idxmax()
    out["r_wo_best"] = float((r.sum() - ds[bd]) / max(1, len(r) - int((T.date == bd).sum())))
    for k in ("up", "down", "flat"):
        m = (T.daytype == k).to_numpy()
        out[f"{k}_n"] = int(m.sum()); out[k] = float(r[m].mean()) if m.any() else None
    return out


def sign_control(T, reps=200, seed=0, col="R"):
    """random-direction control on the same symbol/time entries: flip each trade's side at random; returns p95 of
    the mean R (gross flips sign, spread and costs stay)."""
    rng = np.random.default_rng(seed)
    g, sp, c, w = T.gross.to_numpy(), T.spread.to_numpy(), T.cost.to_numpy(), T.w.to_numpy()
    sh = np.where(T.side.to_numpy() < 0, 1.2, 0.0)
    out = []
    for _ in range(reps):
        f = rng.choice([-1, 1], len(g))
        newshort = np.where(T.side.to_numpy() * f < 0, 1.2, 0.0)
        out.append(np.mean((f * g - sp - (c - sh + newshort)) / w))
    return float(np.percentile(out, 95))


def strict(s, ctrl95):
    b = {"t>=2.5 (R>0)": s.get("r", -1) > 0 and (s.get("t") or -9) >= 2.5,
         "green days>=60%": (s.get("green_days") or 0) >= 0.60,
         "green weeks>=70%": (s.get("green_weeks") or 0) >= 0.70,
         "months>=75%": (s.get("pos_months") or 0) >= 0.75,
         "up/down/flat>0": all((s.get(k) if s.get(k) is not None else -1) > 0 for k in ("up", "down", "flat")),
         "best day<20%": s.get("best_share") is not None and s["best_share"] < 0.20,
         "beats random p95": s.get("r", -9) > ctrl95}
    return b, all(b.values())


def solid(s):
    b = {"R>0": s.get("r", -1) > 0, "t>=2": (s.get("t") or -9) >= 2.0, "green days>=55%": (s.get("green_days") or 0) >= 0.55,
         "green weeks>=60%": (s.get("green_weeks") or 0) >= 0.60}
    return b, all(b.values())


def deflated_sharpe(sr_daily, n_days, n_trials, skew=0.0, kurt=3.0, var_trials=None):
    """Bailey & Lopez de Prado (2014). sr_daily = per-day Sharpe (not annualised). Expected max of n_trials null SRs
    uses the across-trial variance (default 1/n_days, i.e. the null SR std)."""
    from scipy.stats import norm
    v = var_trials if var_trials is not None else 1.0 / n_days
    g = 0.5772156649
    emax = math.sqrt(v) * ((1 - g) * norm.ppf(1 - 1 / n_trials) + g * norm.ppf(1 - 1 / (n_trials * math.e)))
    z = (sr_daily - emax) * math.sqrt(n_days - 1) / math.sqrt(1 - skew * sr_daily + (kurt - 1) / 4 * sr_daily ** 2)
    return float(norm.cdf(z)), float(emax)
