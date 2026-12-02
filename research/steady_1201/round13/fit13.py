"""ROUND 13 FIT step (FIT only; nothing from CHECK / T2 is read or printed).
1. FIT grid (information, every cell counted): selection tmin {mean>0 only, 0.5, 1.0, 1.5, 2.0} x halves {off, on} x
   method {IV, ERC, MDIV} x long/short balance {off, on} x per-setup-day cap {none, 1, 2, 3, 5} = 300 cells. Each cell
   is scored (a) in-sample on all FIT sessions and (b) walk-forward inside FIT: selection + weights on FIT half 1,
   scored on FIT half 2 (bench setups only; in-play rows have no FIT daily series).
2. Six frozen configs, chosen on FIT by robust criteria (FIT t, FIT-halves stability and the FIT walk-forward, not top
   R). The grid showed every uncapped portfolio losing in the FIT walk-forward and the per-setup-day cap the only rule
   positive out-of-half, so C2-C6 use the cap k with the best mean walk-forward Sharpe across the grid; C1 is the
   uncapped broad book (the owner's plain idea) kept as the reference.
Writes out/fit_grid.csv, out/configs13.json (members and frozen weights), out/fit_frozen.json.
    python fit13.py <scratch dir with daily.pkl / meta.pkl>
Educational only - not financial advice."""
import itertools
import json
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import lib13 as L  # noqa: E402

S1 = HERE.parent
FROZEN = {
    "C1": dict(method="IV", tmin=None, halves=False, ls=False, cap=None,
               what="broad: inverse-vol over every unit with FIT mean > 0, no cap (the plain many-weak-setups book)"),
    "C2": dict(method="IV", tmin=None, halves=False, ls=False, cap="FIT", what="C1 + per-setup-day cap k"),
    "C3": dict(method="MDIV", tmin=None, halves=False, ls=False, cap="FIT", kmax=30,
               what="greedy max-diversification (<=30) from the C1 pool, inverse-vol, cap k"),
    "C4": dict(method="ERC", tmin=None, halves=True, ls=False, cap="FIT",
               what="risk parity (ERC) over units with FIT mean > 0 in both FIT halves, cap k"),
    "C5": dict(method="IV", tmin=0.5, halves=True, ls=False, cap="FIT",
               what="inverse-vol over FIT t >= 0.5 and both FIT halves > 0, cap k"),
    "C6": dict(method="IV", tmin=0.5, halves=True, ls=True, cap="FIT", what="C5 + long/short sleeves at equal FIT vol"),
}


def main(S):
    S = Path(S)
    R = pickle.load(open(S / "daily.pkl", "rb"))["FIT"]
    meta = pickle.load(open(S / "meta.pkl", "rb"))
    fit9 = json.load(open(S1 / "round9/out/fit_frozen_results.json"))
    fit10 = json.load(open(S1 / "round10/out/fit_frozen_results.json"))
    IPU = L.inplay_stats(fit9, fit10, [u for u in meta.index if meta.loc[u, "family"] == "INPLAY"])
    days = R["days"]; h = len(days) // 2
    spy = R["spy_oc"]
    rows = []
    grid = list(itertools.product([None, 0.5, 1.0, 1.5, 2.0], [False, True], ["IV", "ERC", "MDIV"], [False, True],
                                  [None, 1, 2, 3, 5]))
    for tmin, halves, method, ls, cap in grid:
        cfg = dict(method=method, tmin=tmin, halves=halves, ls=ls, cap=cap)
        X, U = L.fit_units(R, cap, IPU)
        M = R[f"cap{cap}_LIVE" if cap else "LIVE"]; C = R[f"cap{cap}_cnt" if cap else "cnt"]
        w = L.build(cfg, X, U, meta)
        rec = dict(tmin=tmin, halves=halves, method=method, ls=ls, cap=cap, k=len(w),
                   k_inplay=sum(1 for u in w if meta.loc[u, "family"] == "INPLAY"))
        if w:
            s = L.pstats(*L.port(M, C, w), spy, L.N_PRIOR + len(grid))
            rec.update({f"is_{k}": s[k] for k in ("r", "t", "green_d", "green_w", "pos_m", "sharpe", "best_share", "tpd_w")})
        X1, U1 = L.fit_units(R, cap, IPU.iloc[0:0], days=days[:h])
        w1 = L.build(cfg, X1, U1, meta)
        if w1:
            s = L.pstats(*L.port(M.loc[days[h:]], C.loc[days[h:]], w1), spy, L.N_PRIOR + len(grid))
            rec.update(wf_k=len(w1), **{f"wf_{k}": s[k] for k in ("r", "t", "green_d", "green_w", "sharpe")})
        rows.append(rec)
    G = pd.DataFrame(rows)
    G.to_csv(HERE / "out" / "fit_grid.csv", index=False, float_format="%.5f")
    # C5 cap from the FIT walk-forward of the C1 recipe
    # cap k: the cap value with the best mean FIT walk-forward (half-2) daily Sharpe across all grid cells that use it
    kbest = int(G[G.cap.notna()].groupby("cap").wf_sharpe.mean().idxmax())
    out, fz = {}, {}
    for cid, cfg in FROZEN.items():
        cfg = dict(cfg)
        if cfg["cap"] == "FIT":
            cfg["cap"] = kbest
        X, U = L.fit_units(R, cfg["cap"], IPU)
        w = L.build(cfg, X, U, meta)
        M = R[f"cap{cfg['cap']}_LIVE" if cfg["cap"] else "LIVE"]; C = R[f"cap{cfg['cap']}_cnt" if cfg["cap"] else "cnt"]
        s = L.pstats(*L.port(M, C, w), spy, L.N_PRIOR + len(grid))
        g = G[(G.method == cfg["method"]) & (G.tmin.fillna(-1) == (cfg["tmin"] if cfg["tmin"] is not None else -1)) &
              (G.halves == cfg["halves"]) & (G.ls == cfg["ls"]) &
              (G.cap.fillna(0) == (cfg["cap"] or 0))].iloc[0]
        fz[cid] = dict(k=len(w), k_inplay=int(sum(1 for u in w if meta.loc[u, "family"] == "INPLAY")),
                       k_long=int(sum(1 for u in w if meta.loc[u, "side"] == "long")),
                       k_short=int(sum(1 for u in w if meta.loc[u, "side"] == "short")),
                       fit_insample=s, fit_wf={k: g[k] for k in G.columns if k.startswith("wf_")})
        out[cid] = {**cfg, "units": w}
        print(cid, cfg["what"], "k", len(w), "FIT is r %+.4f t %.2f gd %.0f%% gw %.0f%% Sh %.2f | WF-H2 r %+.4f t %.2f Sh %.2f" % (
            s["r"], s["t"], 100 * s["green_d"], 100 * s["green_w"], s["sharpe"], g.wf_r, g.wf_t, g.wf_sharpe), flush=True)
    json.dump(out, open(HERE / "out" / "configs13.json", "w"), indent=1, sort_keys=True)
    json.dump(dict(n_grid=len(grid), cap_k=kbest, configs=fz), open(HERE / "out" / "fit_frozen.json", "w"), indent=1,
              default=float)
    print("grid cells", len(grid), "C5 cap k", kbest)


if __name__ == "__main__":
    main(sys.argv[1])
