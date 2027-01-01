"""B25 step 2: rebuild the per-trade and per-day record of the 200 GEN-POOL-1222 rules. Source label: 2-year screen.
Educational only - not financial advice.

Engine: the Setup Generator quick screen, unchanged (mcf.research.generator.data.load / screen.spec_mask_idx /
first_rows / evaluate from the code base export, trunk decafa46d). No new simulator (rule 31 / ENG1-A): this script
only lists the trades the screen already scores (first qualifying 5-minute bar per symbol-day) and sums them by day.
  r_screen = the screen's production-cost R (the pool's published basis)
  r_lr8    = r_screen minus B1's LR8 top-up in R: (1.4 bp + 3 bp on a stop fill) / (0.25 x daily ATR in bp of price),
             stop fill = r_screen <= -(stop size) (research/explorer/2026-12-23-B-upday-short-edge/code/common.py
             Panel.r, applied here to both sides; for longs the 1.4 bp has no borrow part, so it is conservative)
Reproduction gate (PREREG): all_n exact and all_exp_r within 0.001R on >= 195 of 200 rules vs pool.csv.
NOTHING here is scored with the April 2025 window removed. The locked block 2024-11-01..2025-02-28 is never read.

    PYTHONPATH=<scratch>/pylib python b2_build.py --trunk <scratch>/trunk --scratch <scratch> [--workers 3]
"""
import argparse, json, os, sys, time
from pathlib import Path

import numpy as np
import pandas as pd

assert not os.environ.get("MCF_HIST_ALLOW_LOCKED"), "the locked block is never read in this study"
REPO = Path(__file__).resolve().parents[4]
OUT = Path(__file__).resolve().parents[1] / "results"
STOP = {"t05s1": 1.0, "t1s1": 1.0, "t1s05": .5, "t05s05": .5, "hold": 1.0, "holdtr": 1.0}     # as B1 common.py
LAST = "2026-12-21"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--trunk", required=True)
    ap.add_argument("--scratch", required=True)
    ap.add_argument("--workers", type=int, default=3)
    a = ap.parse_args()
    trunk, scratch = Path(a.trunk).resolve(), Path(a.scratch).resolve()
    sys.path.insert(0, str(trunk))
    from mcf.research.generator import data as D
    from mcf.research.generator import screen as S
    from mcf.research.generator.spec import Spec
    assert Path(D.__file__).resolve().is_relative_to(trunk), "generator must come from the code base export"
    OUT.mkdir(exist_ok=True)
    t0 = time.time()
    P = D.load(workers=a.workers, log=lambda *x: print(*x, flush=True))
    assert not any("2024-11-01" <= d <= "2025-02-28" for d in P.days), "locked block in panel"
    assert max(P.days) <= LAST, "panel runs past the pool's last session"
    t_panel = round(time.time() - t0)
    print(f"panel: {P.n} rows, {P.n_days} sessions {min(P.days)}..{max(P.days)} ({t_panel}s)", flush=True)

    pool = pd.read_csv(REPO / "research/gen_pool_1222/pool.csv")
    meta = json.loads((REPO / "research/gen_pool_1222/pool_meta.json").read_text())
    assert len(pool) == 200 and pool.pool_id.is_unique
    atrp = P.a["atr_d_pct"]
    tod = P.a["tod"]
    trades, rep = [], []
    for q in pool.itertuples():
        j = json.loads(q.spec_json)
        s = Spec(side=j["side"], window=j["window"], geom=j["geom"], min_adv=j["min_adv"],
                 conds=[tuple(c) for c in j["conds"]])
        assert s.key() == q.spec_key and s.side == q.side and s.geom == q.geom
        ev = S.evaluate(P, s)                                            # the screen's own numbers (gate)
        idx = S.first_rows(P.sd, S.spec_mask_idx(P, s))                  # the same trade list, row by row
        r = P.a[f"r_{s.side}_{s.geom}"][idx].astype(np.float64)
        ok = np.isfinite(r)
        idx, r = idx[ok], r[ok]
        bp = 0.25 * atrp[idx].astype(np.float64) * 100                   # 1R in bp of price
        with np.errstate(divide="ignore", invalid="ignore"):
            lr8 = np.where(bp > 0, r - (1.4 + 3.0 * (r <= -STOP[s.geom])) / bp, np.nan)
        sp = P.split[idx]
        assert len(r) == ev["all"]["n"] and (len(r) == 0 or abs(r.mean() - ev["all"]["exp_r"]) < 6e-5)
        trades.append(pd.DataFrame({
            "pool_id": q.pool_id, "date": P.days[P.day[idx]].astype(str), "symbol": P.sym_names[P.sym_codes[idx]].astype(str),
            "tod": tod[idx].astype(np.int16), "side": s.side, "geom": s.geom,
            "split": np.where(sp == 0, "train", "valid"), "r_screen": r, "r_lr8": lr8,
            "atr_d_pct": atrp[idx].astype(np.float32)}))
        tr, va = r[sp == 0], r[sp == 1]
        d_avg = r.mean() - q.all_exp_r if len(r) else np.nan
        rep.append({
            "pool_id": q.pool_id, "side": s.side, "geom": s.geom,
            "pool_all_n": int(q.all_n), "rebuilt_all_n": len(r), "d_n": len(r) - int(q.all_n),
            "pool_all_exp_r": q.all_exp_r, "rebuilt_all_exp_r": round(float(r.mean()), 6) if len(r) else None,
            "d_all_exp_r": round(float(d_avg), 6), "screen_all_exp_r": ev["all"]["exp_r"],
            "pool_all_day_t": q.all_day_t, "rebuilt_all_day_t": ev["all"]["t"],
            "pool_train_n": int(q.train_n), "rebuilt_train_n": len(tr), "pool_train_exp_r": q.train_exp_r,
            "rebuilt_train_exp_r": round(float(tr.mean()), 6) if len(tr) else None,
            "pool_valid_n": int(q.valid_n), "rebuilt_valid_n": len(va), "pool_valid_exp_r": q.valid_exp_r,
            "rebuilt_valid_exp_r": round(float(va.mean()), 6) if len(va) else None,
            "rebuilt_lr8_all_exp_r": round(float(np.nanmean(lr8)), 6) if len(r) else None,
            "lr8_missing": int(np.isnan(lr8).sum()),
            "n_exact": len(r) == int(q.all_n), "avg_within_0.001": bool(abs(d_avg) <= 0.001),
            "pass": bool(len(r) == int(q.all_n) and abs(d_avg) <= 0.001)})
    rep = pd.DataFrame(rep)
    rep.to_csv(OUT / "repro.csv", index=False)
    T = pd.concat(trades, ignore_index=True)
    for c in ("pool_id", "symbol", "side", "geom", "split"):
        T[c] = T[c].astype("category")
    T.to_parquet(scratch / "pool_trades.parquet", index=False, compression="zstd")
    g = T.groupby(["pool_id", "date"], observed=True)
    days = g.agg(n=("r_screen", "size"), sum_r_screen=("r_screen", "sum"),
                 sum_r_lr8=("r_lr8", lambda x: x.sum(min_count=1)), n_lr8=("r_lr8", "count"),
                 split=("split", "first")).reset_index()
    days["sum_r_screen"] = days["sum_r_screen"].round(5)
    days["sum_r_lr8"] = days["sum_r_lr8"].round(5)
    days = days.sort_values(["pool_id", "date"])
    days.to_csv(OUT / "pool_days.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})
    pd.DataFrame({"date": P.days, "split": np.where(np.asarray(P.days) <= "2025-12-31", "train", "valid")}) \
        .sort_values("date").to_csv(OUT / "panel_days.csv", index=False)
    n_pass = int(rep["pass"].sum())
    res = {
        "source": "2-year screen (generator quick screen, trunk decafa46d, unchanged)",
        "rules": len(rep), "n_exact": int(rep.n_exact.sum()), "avg_within_0.001": int(rep["avg_within_0.001"].sum()),
        "both": n_pass, "gate_need": 195, "gate_pass": bool(n_pass >= 195),
        "exact_all_exp_r_at_4dp": int((rep.screen_all_exp_r == rep.pool_all_exp_r).sum()),
        "train_n_exact": int((rep.pool_train_n == rep.rebuilt_train_n).sum()),
        "valid_n_exact": int((rep.pool_valid_n == rep.rebuilt_valid_n).sum()),
        "max_abs_d_n": int(rep.d_n.abs().max()), "max_abs_d_all_exp_r": float(rep.d_all_exp_r.abs().max()),
        "failed_rules": rep.loc[~rep["pass"], "pool_id"].tolist(),
        "panel": {"rows": int(P.n), "sessions": int(P.n_days), "first": str(min(P.days)), "last": str(max(P.days)),
                  "train_sessions": int(P.n_days_split[0]), "valid_sessions": int(P.n_days_split[1]),
                  "symbols": int(len(P.sym_names))},
        "pool_panel": meta["panel"],
        "trades": int(len(T)), "pool_day_rows": int(len(days)), "lr8_missing_trades": int(T.r_lr8.isna().sum()),
        "trades_by_side": {k: int(v) for k, v in T.side.value_counts().items()},
        "locked_block_read": False, "april_window_removed_anywhere": False,
        "seconds": {"panel": t_panel, "total": round(time.time() - t0)},
        "note": "Educational only - not financial advice."}
    (OUT / "repro.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
