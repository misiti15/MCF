#!/usr/bin/env python3
"""KQ-08 panel loader.  Educational only - not financial advice.

load_dev()      DEV rows (features + outcomes + the 9 planted controls), DEV-FIT and DEV-VAL.
load_hold_x()   HOLDOUT feature rows (no outcome column exists in this file).
load_hold_y()   HOLDOUT outcomes keyed by `rid`; refuses unless the environment has KQ08_HOLDOUT=1.  Only the
                ONE registered holdout script (PREREG section 8, step 5) may set it.
Every load checks the file's sha256 against build/hashes.json (committed) and that no session is after 2026-12-23.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import os

import pandas as pd

SCRATCH = os.environ.get("KQ08_SCRATCH", "/home/user/kq08-scratch")
HERE = os.path.dirname(os.path.abspath(__file__))
HASHES = os.path.join(os.path.dirname(HERE), "build", "hashes.json")
LAST_DAY = dt.date(2026, 12, 23)
FILES = {"dev": "panel_dev.parquet", "plants": "panel_dev_plants.parquet", "hold_x": "panel_hold_x.parquet",
         "hold_y": os.path.join("locked", "panel_hold_y.parquet")}
A_CONT = ["fromOpen", "vwapDistPct", "gap", "volumeRatio", "volumeSurge", "rsi", "rsi5", "rsiSlope", "momentum",
          "sma20_dist_pct", "sma50_dist_pct", "sma20_slope_pct", "macdPct", "emaDiff", "buyPressure", "flow3",
          "flow9prev", "flowFlip", "dist_pdh_atr", "dist_pdl_atr", "dist_hod_atr", "dist_lod_atr", "dayRangePos",
          "dist_round_atr", "upper_wick", "lower_wick", "pricePosition", "atrPct", "heat"]
A_FLAG = ["vwapReclaim", "bear_div", "bull_div"]
B_FACT = ["atr_pct", "ladv", "prng", "rr5", "pdv", "gap_abs", "or20", "rvol20", "fo20"]
C_FACT = ["wr_mean20", "rv_today", "rv_d", "rng_sofar", "rvol_sofar", "ret15", "zero1_so", "lprice"]
FEATS = A_CONT + A_FLAG + B_FACT + C_FACT                       # the 49 single candidates
PAIRS = [("fromOpen", "vwapDistPct"), ("gap", "fromOpen"), ("rsi5", "volumeRatio"), ("dayRangePos", "rvol_sofar"),
         ("fromOpen", "rng_sofar"), ("momentum", "flow3")]
NEG = ["neg_shuf", "neg_noise"]
PLANTS = [f"plant_{s}_{k}" for s in ("mono", "ushape", "clock") for k in ("0002", "0005", "0020")]
Y_COLS = ["p1", "m1", "r_raw_bp", "r_adj_bp", "r_spy_bp", "r_raw_R", "r_adj_R", "y", "abs_y", "side", "size3",
          "rng60_bp", "rng60_R", "n_bars_60", "fut30", "cost_lr8_r", "cost_strict_r", "cost_quote_r", "one_r_bp"]


def _sha(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def _load(key: str, columns=None, check: bool = True) -> pd.DataFrame:
    path = os.path.join(SCRATCH, FILES[key])
    if check:
        want = json.load(open(HASHES))["files"][FILES[key]]["sha256"]
        assert _sha(path) == want, f"{path}: sha256 differs from build/hashes.json"
    df = pd.read_parquet(path, columns=columns)
    if "session" in df:
        assert pd.to_datetime(df["session"]).max().date() <= LAST_DAY
    return df


def load_dev(columns=None, plants: bool = True, check: bool = True) -> pd.DataFrame:
    df = _load("dev", columns, check)
    if plants and columns is None:
        p = _load("plants", None, check)
        assert (p["rid"].to_numpy() == df["rid"].to_numpy()).all()
        df = pd.concat([df, p.drop(columns="rid")], axis=1)
    assert set(df["block"].astype(str).unique()) <= {"DEVFIT", "DEVVAL"} if "block" in df else True
    return df


def load_hold_x(columns=None, check: bool = True) -> pd.DataFrame:
    df = _load("hold_x", columns, check)
    assert not (set(df.columns) & set(Y_COLS)), "outcome column in the holdout feature file"
    return df


def load_hold_y(columns=None, check: bool = True) -> pd.DataFrame:
    if os.environ.get("KQ08_HOLDOUT") != "1":
        raise PermissionError("holdout outcomes are locked: only the registered holdout script may open them "
                              "(PREREG section 8 step 5; set KQ08_HOLDOUT=1 there and nowhere else)")
    return _load("hold_y", columns, check)
