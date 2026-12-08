"""Forward moves from 09:50 (px = close of the 09:49 bar, the harness convention for t = 09:50) to 11:00 (close of the
10:59 bar) and to 15:55 (close of the 15:54 bar), with MFE/MAE over each span, in ATR (ATR14 known at the open, harness daily
panel). Uses the swarm_1207 harness loaders (locked block filtered inside the read). Educational only - not financial advice.
usage: build_targets.py <symbols.txt> <out.parquet> <windows comma list e.g. T2,X>"""
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pandas as pd
sys.path.insert(0, "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/wt_ov_NEWDATA/research/swarm_1207/harness")
import swarmlib as S

I950, I1059, I1554 = 19, 89, 384   # minute index after 09:30 (bar START): 09:49 bar = 19

def one(arg):
    sym, win = arg
    b = S.load_1min(sym, win)
    if not len(b):
        return None
    dates, O, Hh, L, C, V, Cf, last = S.grid(b)
    px = Cf[:, I950 - 1 + 1 - 1]  # close of the 09:49 bar
    px = Cf[:, 19]
    out = {"symbol": sym, "date": dates, "px": px, "o930": O[:, 0]}
    for lab, j in (("60", I1059), ("rod", I1554)):
        end = Cf[:, j]
        hh = np.nanmax(Hh[:, 20:j + 1], axis=1); ll = np.nanmin(L[:, 20:j + 1], axis=1)
        out[f"c_{lab}"] = end; out[f"h_{lab}"] = hh; out[f"l_{lab}"] = ll
    out["full"] = last >= I1554
    return pd.DataFrame(out)

if __name__ == "__main__":
    syms = [s.strip() for s in open(sys.argv[1]) if s.strip()]
    wins = sys.argv[3].split(",")
    import warnings; warnings.filterwarnings("ignore")
    with ProcessPoolExecutor(6) as ex:
        parts = [p for p in ex.map(one, [(s, w) for w in wins for s in syms]) if p is not None]
    T = pd.concat(parts, ignore_index=True)
    dp = pd.concat([pd.read_parquet(f"{S.PANEL}/daily_{w}.parquet", columns=["symbol", "date", "atr", "adv20", "atr_pct", "gap_pct", "pc", "o"])
                    for w in wins])
    dp["symbol"] = dp.symbol.astype(str); dp["date"] = pd.to_datetime(dp.date).dt.strftime("%Y-%m-%d")
    T = T.merge(dp, on=["symbol", "date"], how="inner")
    a = T.atr
    for lab in ("60", "rod"):
        T[f"f_{lab}_atr"] = (T[f"c_{lab}"] - T.px) / a
        T[f"mfe_{lab}_atr"] = (T[f"h_{lab}"] - T.px) / a
        T[f"mae_{lab}_atr"] = (T[f"l_{lab}"] - T.px) / a
    T["tod"] = 950
    T = T[T.full & T.atr.notna() & T.px.notna()].drop(columns=[c for c in T.columns if c[:2] in ("c_", "h_", "l_")])
    S.no_locked(T.date)
    T.to_parquet(sys.argv[2]); print(len(T), T.date.min(), T.date.max())
