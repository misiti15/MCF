"""ROUND 6 feature panel from the 1-minute order-flow cache. One row per (date, symbol, decision minute m); the
decision is taken at the close of minute m (all inputs from minutes <= m) and trades at the execution quote of minute
m+1 (NBBO prevailing at minute start + 1 s). Exit at the execution quote of minute m+1+h.

Features (12; strategies combine 3-10 of them):
  ofi1, ofi5, ofi15  depth-normalised OFI summed over 1/5/15 minutes, scaled by the expanding in-day std of the 1-minute
                     value (minutes <= m) and sqrt(k)
  tsi1, tsi5, tsi15  trade-sign imbalance (buy-sell)/(buy+sell) volume, Lee-Ready vs the prior quote
  qimb, qimb5        NBBO size imbalance at the minute end / mean of the last 5 minute-ends
  micro              (microprice - mid) / spread at the minute end, in [-0.5, 0.5]
  sprst              mean quoted spread in minute m / median of the minute means so far today
  vburst             volume of minute m / mean volume of minutes m-30..m-1
  spy_ofi5, qqq_ofi5 the same ofi5 for SPY / QQQ (market context)
  ret5, ret15        mid return over 5 / 15 minutes, bps (price control)
Labels per hold h in (5, 15, 30, 60): mid return (bps) between the two execution quotes, quoted half spreads at entry
and exit (bps of mid), long/short returns that pay the spread (buy ask, sell bid), sigma_h (in-day trailing 30-min
std of 1-minute mid returns x sqrt(h), minutes <= m) for the notional stop width.
SPY day type (open->close mid, +-0.3 %) is attached for result splits only. Educational only - not financial advice."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
from tick import COLS

HERE = Path(__file__).parent
C = {c: i for i, c in enumerate(COLS)}
HOLDS = (1, 2, 5, 15, 30, 60)   # 1 and 2 are diagnostic-only (gross edge decay)
M0, M1 = 14, 324          # decisions at the close of minutes 14..324 (09:45..14:55 ET)


def load(cache, split):
    days = json.load(open(HERE / "out/days.json"))[split]; uni = json.load(open(HERE / "out/universe.json"))[split]
    syms = uni["context"] + uni["stocks"]
    A = np.full((len(days), len(syms), 390, len(COLS)), np.nan, np.float32)
    for i, d in enumerate(days):
        assert not ("2024-11-01" <= d <= "2025-02-28")
        for j, s in enumerate(syms):
            f = Path(cache) / f"{split}_{s}_{d}.npy"
            if f.exists():
                A[i, j] = np.load(f)
    return days, syms, A


def _roll(x, k):
    """trailing sum over k minutes along the last axis (inclusive)."""
    c = np.nancumsum(np.nan_to_num(x), axis=-1)
    out = c.copy(); out[..., k:] = c[..., k:] - c[..., :-k]
    return out


def features(A):
    ofi = A[..., C["ofi"]]; dep = A[..., C["depth"]]
    o1 = ofi / np.where(dep > 0, dep, np.nan)
    o1 = np.nan_to_num(o1)
    n = np.arange(1, 391)
    m1 = np.cumsum(o1, -1) / n; m2 = np.cumsum(o1 ** 2, -1) / n
    sd = np.sqrt(np.maximum(m2 - m1 ** 2, 1e-12)); sd[..., :10] = sd[..., 10:11]
    F = {}
    for k in (1, 5, 15):
        F[f"ofi{k}"] = _roll(o1, k) / (sd * np.sqrt(k))
    bv, sv = np.nan_to_num(A[..., C["bvol"]]), np.nan_to_num(A[..., C["svol"]])
    for k in (1, 5, 15):
        b, s = _roll(bv, k), _roll(sv, k)
        F[f"tsi{k}"] = (b - s) / np.where(b + s > 0, b + s, np.nan)
    q = A[..., C["qimb"]]
    F["qimb"] = q; F["qimb5"] = _roll(np.nan_to_num(q), 5) / 5
    F["micro"] = A[..., C["micro"]] / np.where(A[..., C["spr"]] > 0, A[..., C["spr"]], np.nan)
    F["micro"] = np.nan_to_num(F["micro"])
    sm = A[..., C["spr_mean"]]
    med = np.full_like(sm, np.nan)
    for t in range(5, 390):
        med[..., t] = np.nanmedian(sm[..., :t + 1], -1)
    F["sprst"] = sm / med
    v = np.nan_to_num(A[..., C["vol"]])
    pm = (_roll(v, 31) - v) / 30
    F["vburst"] = v / np.where(pm > 0, pm, np.nan)
    mid = A[..., C["mid"]]
    for k in (5, 15):
        F[f"ret{k}"] = np.full_like(mid, np.nan); F[f"ret{k}"][..., k:] = (mid[..., k:] / mid[..., :-k] - 1) * 1e4
    r1 = np.full_like(mid, np.nan); r1[..., 1:] = (mid[..., 1:] / mid[..., :-1] - 1) * 1e4
    s30 = np.full_like(mid, np.nan)
    for t in range(10, 390):
        s30[..., t] = np.nanstd(r1[..., max(1, t - 29):t + 1], -1)
    F["sig1"] = s30
    return F


def panel(cache, split):
    days, syms, A = load(cache, split)
    F = features(A)
    D, S = len(days), len(syms)
    mids = np.arange(M0, M1 + 1)
    bid, ask = A[..., C["q1_bid"]], A[..., C["q1_ask"]]
    # rows for every symbol incl. SPY / QQQ (index 0 / 1; flagged ctx=1, tradable only in the index-only configs)
    rows = {"date": np.repeat(np.array(days), S * len(mids)),
            "sym": np.tile(np.repeat(np.array(syms), len(mids)), D), "m": np.tile(mids, D * S),
            "ctx": np.tile(np.repeat((np.arange(S) < 2).astype(np.int8), len(mids)), D)}
    sl = lambda x: x[:, :, M0:M1 + 1].reshape(-1)
    for k, x in F.items():
        rows[k] = sl(x).astype(np.float32)
    rows["spy_ofi5"] = np.repeat(F["ofi5"][:, 0, M0:M1 + 1][:, None, :], S, 1).reshape(-1).astype(np.float32)
    rows["qqq_ofi5"] = np.repeat(F["ofi5"][:, 1, M0:M1 + 1][:, None, :], S, 1).reshape(-1).astype(np.float32)
    rows["spy_ret15"] = np.repeat(F["ret15"][:, 0, M0:M1 + 1][:, None, :], S, 1).reshape(-1).astype(np.float32)
    b0, a0 = bid[:, :, M0 + 1:M1 + 2], ask[:, :, M0 + 1:M1 + 2]
    rows["px"] = ((b0 + a0) / 2).reshape(-1)
    rows["hs0"] = ((a0 - b0) / (a0 + b0) * 1e4).reshape(-1).astype(np.float32)
    for h in HOLDS:
        e = np.arange(M0 + 1 + h, M1 + 2 + h); ok = e <= 389
        b1 = np.full_like(b0, np.nan); a1 = np.full_like(a0, np.nan)
        b1[..., ok] = bid[:, :, e[ok]]; a1[..., ok] = ask[:, :, e[ok]]
        rows[f"g{h}"] = (((b1 + a1) / (b0 + a0)) - 1).reshape(-1) * 1e4
        rows[f"hs{h}"] = ((a1 - b1) / (a1 + b1) * 1e4).reshape(-1).astype(np.float32)
        rows[f"L{h}"] = ((b1 / a0) - 1).reshape(-1) * 1e4
        rows[f"S{h}"] = (1 - (a1 / b0)).reshape(-1) * 1e4
    spyo = (A[:, 0, 389, C["mid"]] / A[:, 0, 0, C["mid"]] - 1) * 100
    dt = np.where(spyo > 0.3, "up", np.where(spyo < -0.3, "down", "flat"))
    rows["daytype"] = np.repeat(dt, S * len(mids))
    df = pd.DataFrame(rows)
    cov = {"symdays_expected": D * S, "symdays_present": int(np.isfinite(A[..., 0, C["mid"]]).sum() + 0),
           "symdays_with_quotes": int((np.nansum(A[..., C["n_q"]], -1) > 0).sum())}
    return df, cov


if __name__ == "__main__":
    cache, split, out = sys.argv[1:4]
    df, cov = panel(cache, split)
    df.to_parquet(out)
    print(split, df.shape, cov, df.isna().mean().round(3).to_dict())
