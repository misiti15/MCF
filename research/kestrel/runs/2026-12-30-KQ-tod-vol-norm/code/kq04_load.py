#!/usr/bin/env python3
"""KQ-04 loaders.  Educational only - not financial advice.

Stage 2-4 (analysts, skeptics): use load_dev / load_shapes_dev / load_symday_dev ONLY.  They read nothing dated
after 2026-06-30 and assert it.  The holdout loaders refuse to run unless the caller passes the frozen-spec
hash written in FREEZE.md (stage 5), so a stray call cannot open the holdout by accident.
"""
from __future__ import annotations

import datetime as dt
import os

import pandas as pd
import pyarrow.dataset as ds

S = os.environ.get("KQ04_SCRATCH", "/home/user/kq04-scratch")
LOCK_LO, LOCK_HI = dt.date(2024, 11, 1), dt.date(2025, 2, 28)
DEV_END = dt.date(2026, 6, 30)
LAST_DAY = dt.date(2026, 12, 23)          # nothing on or after 2026-12-28 exists in any file


def _check(df: pd.DataFrame, hi: dt.date) -> pd.DataFrame:
    if len(df):
        assert df["session"].max() <= hi <= LAST_DAY, "session beyond the allowed block"
        assert df["session"].min() > LOCK_HI, "locked block"
    return df


def load_dev(columns: list[str] | None = None, months: list[str] | None = None, fit_score_only: bool = True) -> pd.DataFrame:
    """panel_dev (FIT + VALIDATION, 2-year history bars).  `columns`: always pass a subset (the full panel is
    ~3.7 GB in RAM).  `months`: e.g. ["2025-06", "2025-07"].  fit_score_only drops purge != 0 sessions
    (purge 1 = first 5 VALIDATION sessions; purge 2 = FIT sessions before the first fitted one, 2025-04-22)."""
    cols = None if columns is None else sorted(set(columns) | {"session", "purge"})
    base = os.path.join(S, "panel_dev.parquet")
    files = sorted(os.listdir(base)) if months is None else [f"part-{m}.parquet" for m in months]
    df = ds.dataset([os.path.join(base, f) for f in files]).to_table(columns=cols).to_pandas()
    _check(df, DEV_END)
    return df[df["purge"] == 0].reset_index(drop=True) if fit_score_only else df


def load_shapes_dev() -> pd.DataFrame:
    """Pooled shapes P1 / P3 for sessions <= 2026-06-30: session, liq, k5, q, shape_p1, shape_p3, n_sessions."""
    return _check(pd.read_parquet(os.path.join(S, "shapes_dev.parquet")), DEV_END)


def load_symday_dev() -> pd.DataFrame:
    df = pd.read_parquet(os.path.join(S, "symday.parquet"), filters=[("session", "<=", DEV_END)])
    return _check(df, DEV_END)


def with_u2(df: pd.DataFrame, shapes: pd.DataFrame, q: str) -> pd.DataFrame:
    """Adds u2p1_<q>, u2p3_<q>, u2p2_<q> (= q1 / shape).  Needs columns session, liq, k5, q1_<q>, g2_<q>."""
    s = shapes[shapes["q"] == q][["session", "liq", "k5", "shape_p1", "shape_p3"]]
    out = df.merge(s, on=["session", "liq", "k5"], how="left", validate="m:1")
    out[f"u2p1_{q}"] = out[f"q1_{q}"] / out.pop("shape_p1")
    out[f"u2p3_{q}"] = out[f"q1_{q}"] / out.pop("shape_p3")
    out[f"u2p2_{q}"] = out[f"q1_{q}"] / out[f"g2_{q}"]
    return out


def load_holdout(freeze_sha256: str, columns_x: list[str] | None = None, with_y: bool = True) -> pd.DataFrame:
    """STAGE 5 ONLY, once.  `freeze_sha256` must equal the SPEC.json hash recorded in FREEZE.md."""
    run = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    fz = os.path.join(run, "FREEZE.md")
    assert os.path.exists(fz) and freeze_sha256 and freeze_sha256 in open(fz).read(), "no freeze: holdout stays closed"
    x = ds.dataset(os.path.join(S, "panel_hold_x.parquet")).to_table(columns=columns_x).to_pandas()
    if with_y:
        y = ds.dataset(os.path.join(S, "panel_hold_y.parquet")).to_table().to_pandas()
        assert (x["symbol"].astype(str).to_numpy() == y["symbol"].astype(str).to_numpy()).all() and (x["k5"].to_numpy() == y["k5"].to_numpy()).all()
        assert (x["session"].to_numpy() == y["session"].to_numpy()).all()
        for c in ("p1", "fwd30_r", "fwd60_r", "fwd60s_r", "rng60_r", "n_bars_60", "y_floor"):
            x[c] = y[c].to_numpy()
    return _check(x, LAST_DAY)
