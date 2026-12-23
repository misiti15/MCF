"""MECHPLATEAU step 2 post-process: neighbour runs -> LR8 lots (P1) -> neighbourhood statistics per setup.
Engine: FASTSIG v1.1 (lone setup, O2 frozen live book, leave-own-quotes-out). Educational only - not financial advice."""
import glob
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fs_post as FP  # noqa: E402

C = FP.C
MIN_N = 3
TAU_REP = 0.075


def lots():
    p = HERE / "data/nb_lots.parquet"
    rows, stats = [], []
    for f in sorted(glob.glob(str(HERE / "runs/*/20*/*.stats.json"))):
        st = json.load(open(f))
        stats.append({k: st.get(k) for k in ("setup", "nb", "axis", "step", "day", "wall", "cpu", "t_prefilter", "t_run",
                                              "symbols_run", "quotes_removed", "error")})
        tf = f.replace(".stats.json", ".trades.csv.gz")
        try:
            tr = pd.read_csv(tf)
        except (pd.errors.EmptyDataError, FileNotFoundError):
            continue
        if not len(tr):
            continue
        tr = tr[tr["broker_order_id"].notna()]
        key = tr["date"].astype(str).str[:10] + "|" + tr["broker_order_id"].astype(str)
        for oid, g in tr.groupby(key):
            f0 = g.iloc[0]
            e, s = float(f0["entry"]), float(f0["stop"])
            q = float(pd.to_numeric(g["shares"], errors="coerce").abs().sum())
            risk = abs(e - s) * q
            parts = [x for _, row in g.iterrows() for x in C.parts_from_row(row)]
            pnl = float(pd.to_numeric(g["pnl"], errors="coerce").sum())
            tgt = f0.get("target")
            tgt = None if pd.isna(tgt) else float(tgt)
            cost = C.lot_costs(int(f0["side"]), e, q, parts, tgt, st["day"], FP.MODEL)["total"]
            rows.append(dict(setup=st["setup"], nb=st["nb"], symbol=f0["symbol"], side=int(f0["side"]),
                             date=st["day"], entry_time=f0["entry_time"], exit_reason=str(f0["exit_reason"]),
                             r=(pnl - cost) / risk - FP.CONST if risk > 0 else np.nan))
    P = pd.DataFrame(rows)
    P.to_parquet(p)
    S = pd.DataFrame(stats)
    S.to_parquet(HERE / "data/nb_stats.parquet")
    return P, S


def nbstats(P, grids, days_of, B=200, seed=11):
    rng = np.random.default_rng(seed)
    out = []
    for s, g in grids.items():
        ids = [n["id"] for n in g]
        meta = {n["id"]: n for n in g}
        days = days_of[s]
        x = P[P.setup == s]
        # per neighbour per day (count, sum)
        cnt = np.zeros((len(ids), len(days))); sm = np.zeros((len(ids), len(days)))
        for i, nb in enumerate(ids):
            xx = x[x.nb == nb]
            for j, d in enumerate(days):
                v = xx[xx.date == d].r.dropna()
                cnt[i, j] = len(v); sm[i, j] = v.sum()

        def stat(c, m):
            n = c.sum(1)
            avg = np.where(n > 0, m.sum(1) / np.maximum(n, 1), np.nan)
            ok = n >= MIN_N
            med = float(np.nanmedian(avg[ok])) if ok.any() else np.nan
            return n, avg, ok, med
        n, avg, ok, med = stat(cnt, sm)
        bs = []
        for _ in range(B):
            w = np.bincount(rng.integers(0, len(days), len(days)), minlength=len(days))
            bs.append(stat(cnt * w, sm * w)[3])
        bs = np.array(bs, dtype=float)
        se = float(np.nanstd(bs)) if np.isfinite(bs).sum() > 10 else np.nan
        ci = 0
        c_avg = avg[ids.index("C")]
        # slope / curvature along each axis (per unit step, numeric condition axes use quantile steps)
        slopes, curvs = [], []
        axes = {}
        for i, nb in enumerate(ids):
            if nb == "C" or not ok[i]:
                continue
            axes.setdefault(meta[nb]["axis"], []).append((float(meta[nb]["step"]), avg[i]))
        for ax, pts in axes.items():
            pts = sorted(pts + ([(0.0, c_avg)] if ok[ids.index("C")] else []))
            if len(pts) >= 2:
                xs, ys = np.array([p[0] for p in pts]), np.array([p[1] for p in pts])
                if np.ptp(xs) > 0:
                    unit = 0.05 if ax.startswith("cond") else 1.0
                    b = np.polyfit(xs / unit, ys, 1)[0]
                    slopes.append(abs(b))
                if len(pts) >= 3 and np.ptp(xs) > 0:
                    unit = 0.05 if ax.startswith("cond") else 1.0
                    c2 = np.polyfit(xs / unit, ys, 2)[0]
                    curvs.append(c2)
        okv = avg[ok]
        rank = float((okv < c_avg).mean()) if ok[ids.index("C")] and len(okv) > 1 else np.nan
        out.append(dict(setup=s, n_nb=len(ids) - 1, n_counted=int(ok.sum()), centre_n=int(n[ids.index("C")]),
                        centre_avg=c_avg, NB_MED=med, NB_SE=se, NB_POS=float((okv > 0).mean()) if len(okv) else np.nan,
                        NB_SLOPE=float(np.mean(slopes)) if slopes else np.nan,
                        NB_CURV=float(np.mean(curvs)) if curvs else np.nan, NB_RANK=rank,
                        NB_ISO=(c_avg - med) if np.isfinite(c_avg) and np.isfinite(med) else np.nan,
                        nb_lots=int(n.sum()), iv_m=med,
                        iv_s=float(np.sqrt((se if np.isfinite(se) else 0.1) ** 2 + TAU_REP ** 2))))
    return pd.DataFrame(out)


def main():
    P, S = lots()
    grids, days_of = {}, {}
    pop = pd.read_json(HERE / "popP.json")
    use = json.loads((HERE / "popP_run.json").read_text())
    for r in pop[pop.setup.isin(use)].itertuples():
        G = json.loads((HERE / "grids" / f"{r.setup[:90]}.json").read_text())
        grids[r.setup] = G.get("grid", [])
        days_of[r.setup] = list(r.days)[:3]   # Addendum E
    T = nbstats(P, grids, days_of)
    T.to_csv(HERE / "plateau.csv", index=False)
    print(T.to_string())
    S = S[S.error.isna()] if "error" in S else S
    sp = dict(runs=int(len(S)), wall_mean=float(S.wall.mean()), wall_median=float(S.wall.median()),
              cpu_mean=float(S.cpu.mean()), wall_p90=float(S.wall.quantile(.9)),
              per_candidate_neighbourhood_wall_per_session=float(S.groupby(["setup", "day"]).wall.sum().mean()),
              per_candidate_neighbourhood_cpu_per_session=float(S.groupby(["setup", "day"]).cpu.sum().mean()),
              neighbours_per_candidate=float(S.groupby("setup").nb.nunique().mean()))
    json.dump(sp, open(HERE / "speed.json", "w"), indent=1)
    print(sp)


if __name__ == "__main__":
    main()
