#!/usr/bin/env python3
"""KQ-08 look-ahead / seam test.  Educational only - not financial advice.  NOTHING IS SCORED.

For each test session d and each decision minute m_t:
  1. the 1-minute pack is downloaded again; the trailing state is rebuilt from the 32 pack sessions before d;
  2. BASE rows of d are rebuilt and compared, cell by cell, with the rows the full build wrote (window = full);
  3. every bar of d with m >= m_t is changed (prices x 1.37, volume x 7) and the rows are rebuilt:
     - every FEATURE / key / control cell of the rows with decision minute <= m_t must be IDENTICAL (0 changes);
     - sanity: outcome cells at m_t and feature cells at later minutes must change (the change is seen).
Also: rows dated on or after d inside d's own 1day pack are counted (they exist; the builder must not use them),
and the daily facts are recomputed with those rows physically removed (must be identical).
Only equality counts are printed; no outcome value is summarised.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import sys

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_kq08 as B  # noqa: E402

kq = B.kq
OUT = os.environ.get("KQ08_SCRATCH", "/home/user/kq08-scratch")
TESTS = ["2025-06-13", "2025-12-01", "2026-03-17", "2026-08-14", "2026-10-06", "2026-12-03"]


def pack_z(r: dict, daily: pd.DataFrame, meta: dict) -> dict:
    d = pd.DataFrame({"symbol": r["syms"]}).merge(daily, on="symbol", how="left")
    z = {k: v for k, v in r.items() if k != "_meta"}
    for c in B.DAILY2[1:]:
        z["d_" + c] = pd.to_numeric(d[c]).to_numpy(float)
    z["meta"] = meta
    return z


def same(a: pd.DataFrame, b: pd.DataFrame, cols) -> int:
    """Number of differing cells (NaN = NaN) after the same cast the parquet writer applies."""
    n = 0
    for c in cols:
        x, y = a[c].to_numpy(), b[c].to_numpy()
        if x.dtype.kind in "fc" or y.dtype.kind in "fc":
            x, y = x.astype(np.float32), y.astype(np.float32)
            n += int((~((x == y) | (np.isnan(x) & np.isnan(y)))).sum())
        elif c == "session":
            n += int((pd.to_datetime(a[c]).to_numpy() != pd.to_datetime(b[c]).to_numpy()).sum())
        elif x.dtype.kind in "biu" or y.dtype.kind in "biu":           # bool in memory, int8 in the parquet file
            n += int((x.astype(np.int64) != y.astype(np.int64)).sum())
        else:
            n += int((x.astype(str) != y.astype(str)).sum())
    return n


def main():
    ses = pd.read_csv(os.path.join(OUT, "sessions.csv"))
    days = [dt.date.fromisoformat(x) for x in ses["session"]]
    all_syms = json.load(open(os.path.join(OUT, "meta", "all_syms.json")))
    gidx_of = {x: i for i, x in enumerate(all_syms)}
    eb = B.etf_beta_map("/home/user/MCF")
    prior = np.array([float(eb.get(x.upper(), 1.0)) for x in all_syms])
    assets = kq.list_assets(OUT)
    days_all = kq.pack_days(assets)
    res = []
    xcols = [c for c in B.X_COLS if c not in ("block", "dblock", "tier", "dpurge")]
    for ds in TESTS:
        d = dt.date.fromisoformat(ds)
        di = days.index(d)
        row = ses.iloc[di]
        st = B.State(len(all_syms))
        for j in range(di - 32, di):
            B.process_session(st, B.load_s5(os.path.join(OUT, "s5", f"{days[j]}.npz")), days[j], j, gidx_of, prior, -1, False)
        raw = kq.download(assets, "1min", d, OUT)
        syms, O, H, L, C, V, stats = kq.load_minute_grid(raw, d)
        os.remove(raw)
        daily, dinfo = kq.get_daily(assets, d, OUT, days_all)
        stored = B.load_s5(os.path.join(OUT, "s5", f"{d}.npz"))
        meta = stored["meta"]
        r0 = B.reduce_arrays(syms, O, H, L, C, V)
        z0 = pack_z(r0, daily, meta)
        n_npz = sum(int(not np.array_equal(z0[k], stored[k], equal_nan=True)) for k in z0 if k not in ("meta", "syms"))
        x0, y0, _ = B.process_session(st.copy(), z0, d, di, gidx_of, prior, int(row.k_idx), True)
        f = "panel_hold_x.parquet" if row.block == "HOLD" else "panel_dev.parquet"
        full = pq.read_table(os.path.join(OUT, f), columns=xcols,
                             filters=[("session", "=", pd.Timestamp(d).date())]).to_pandas()
        full = full.sort_values("rid").reset_index(drop=True)
        xb = x0.sort_values("rid").reset_index(drop=True)
        ok_rows = len(full) == len(xb) and (full["rid"].to_numpy() == xb["rid"].to_numpy()).all()
        out = {"session": ds, "block": row.block, "rows": int(len(x0)), "npz_arrays_differ_from_stored": n_npz,
               "window_vs_full_same_rows": bool(ok_rows),
               "window_vs_full_cells_differ": same(full, xb, xcols) if ok_rows else -1, "by_time": []}
        # ---- own-day rows inside the 1day pack
        if d >= kq.DAILY_OWN_FROM:
            p = kq.download(assets, "1day", d, OUT)
            assert kq.footer_min_date(p) >= kq.FOOTER_MIN
            dd = pd.read_parquet(p)
            dates = dd["ts"].dt.tz_convert("America/New_York").dt.date
            out["daily_pack_rows_on_or_after_session"] = int((dates >= d).sum())
            cut = p + ".cut.parquet"
            dd[dates < d].to_parquet(cut, index=False)
            a, b = B.daily_features2(p, d), B.daily_features2(cut, d)
            out["daily_facts_cells_differ_when_own_rows_removed"] = same(a, b, B.DAILY2)
            os.remove(p)
            os.remove(cut)
        mm = np.arange(390)
        for ti, mt in enumerate(B.T5):
            fac = np.where(mm >= mt, 1.37, 1.0)[None, :]
            r1 = B.reduce_arrays(syms, O * fac, H * fac, L * fac, C * fac, V * np.where(mm >= mt, 7.0, 1.0)[None, :])
            x1, y1, _ = B.process_session(st.copy(), pack_z(r1, daily, meta), d, di, gidx_of, prior, int(row.k_idx), True)
            a, b = x0[x0.ti <= ti].reset_index(drop=True), x1[x1.ti <= ti].reset_index(drop=True)
            same_rows = len(a) == len(b) and (a["rid"].to_numpy() == b["rid"].to_numpy()).all()
            n_feat = same(a, b, xcols) if same_rows else -1
            ya, yb = y0[x0.ti.to_numpy() == ti], y1[x1.ti.to_numpy() == ti]
            n_y = int((~np.isclose(ya["p1"].to_numpy(), yb["p1"].to_numpy(), equal_nan=True)).sum())
            la, lb = x0[x0.ti > ti], x1[x1.ti > ti]
            n_later = int((la["p0"].to_numpy() != lb["p0"].to_numpy()).sum()) if len(la) == len(lb) else len(la)
            out["by_time"].append({"m_t": int(mt), "rows_at_or_before": int(len(a)), "same_rows": bool(same_rows),
                                   "feature_cells_changed": n_feat, "cells_compared": int(len(a) * len(xcols)),
                                   "outcome_rows_changed_at_m_t": n_y, "outcome_rows_at_m_t": int(len(ya)),
                                   "later_feature_rows_changed": n_later, "later_rows": int(len(la))})
        print(json.dumps(out), flush=True)
        res.append(out)
    tot = sum(t["feature_cells_changed"] for r in res for t in r["by_time"])
    cmp_ = sum(t["cells_compared"] for r in res for t in r["by_time"])
    summ = {"sessions": len(res), "tests": sum(len(r["by_time"]) for r in res), "feature_cells_compared": cmp_,
            "feature_cells_changed": tot,
            "window_vs_full_cells_differ": sum(r["window_vs_full_cells_differ"] for r in res),
            "results": res}
    os.makedirs(os.path.join(os.path.dirname(HERE), "build"), exist_ok=True)
    json.dump(summ, open(os.path.join(os.path.dirname(HERE), "build", "lookahead.json"), "w"), indent=1)
    print("TOTAL feature cells changed:", tot, "of", cmp_)


if __name__ == "__main__":
    main()
