"""COMBINED candidate CMB2 (skeptic/verify step). Educational only - not financial advice. Research only: Hunch
output must not drive orders.

p_up = sigmoid( (logit(p_micro) + logit(p_ctx)) / 2 )   -- equal weights, nothing fitted on DEV
  p_micro = features-micro p13 (mean of HGB + LR on 43 micro + last-1-min inputs; walk-forward 240-session window,
            refit every 40)                                   -> ../features-micro/track.py predict / Frozen
  p_ctx   = features-context C5 (L2 logistic on 26 Hunch inputs + context sets A, B, P + ToD dummies + ticker
            one-hot; trailing 250 sessions, refit every 20) -> ../features-context/track.py predict(config="C5")
Each component keeps its own feature builder and refit protocol. DEV (2-year cache replay, 2025-09-02..2026-11-10):
hit 52.172% vs base 51.094% -> edge +1.079 pp, day-t 11.53, log-loss skill +0.241%, ECE 0.0023 (verify/eval/CMB2_*).
No-tree fallback LIN2 = same with features-micro c11 (LR only) in place of p13: edge +1.058 pp (CMB2-LIN2 +0.02, t 1.0).
Abstention: guess only the top-K names per bar by |p_up - 0.5| (K = 40 ~ 20% coverage, K = 20 ~ 10%): guess_mask_topk.
"""
from __future__ import annotations
import importlib.util
from pathlib import Path
import numpy as np
import pandas as pd

HU = Path(__file__).resolve().parent.parent


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _lg(p):
    p = np.clip(np.asarray(p, float), 1e-6, 1 - 1e-6)
    return np.log(p / (1 - p))


def combine(p_micro, p_ctx) -> np.ndarray:
    return 1 / (1 + np.exp(-(_lg(p_micro) + _lg(p_ctx)) / 2))


def predict(train_micro: pd.DataFrame, test_micro: pd.DataFrame, train_ctx: pd.DataFrame, test_ctx: pd.DataFrame
            ) -> np.ndarray:
    """Rows of test_micro and test_ctx must be the same (symbol, ts) rows in the same order. Each train frame follows
    its own component's window (micro: trailing 240 sessions; ctx: trailing 250) and holds only sessions before the
    first test session."""
    TM = _load("tm_micro", HU / "features-micro" / "track.py")
    TC = _load("tm_ctx", HU / "features-context" / "track.py")
    return combine(TM.predict(train_micro, test_micro), TC.predict(train_ctx, test_ctx, config="C5"))


def guess_mask_topk(p_up, bar_key, k=40) -> np.ndarray:
    """True for the k most confident rows (|p_up - 0.5|) within each bar (bar_key = same decision time)."""
    p_up = np.asarray(p_up, float); bar_key = np.asarray(bar_key)
    o = np.lexsort((-np.abs(p_up - 0.5), bar_key)); bk = bar_key[o]
    first = np.r_[0, np.flatnonzero(bk[1:] != bk[:-1]) + 1]
    rank = np.arange(len(o)) - np.repeat(first, np.diff(np.r_[first, len(o)]))
    m = np.zeros(len(p_up), bool); m[o[rank < k]] = True
    return m


if __name__ == "__main__":  # self-test (run verify/align.py first to rebuild verify/preds_dev.npz)
    import sys
    V = HU / "verify"
    P = np.load(V / "preds_dev.npz")
    c = combine(P["p13"], P["C5"])
    ref = np.load(V / "CMB2_DEV.npy")
    print("max |diff| vs verified CMB2:", float(np.abs(c - ref).max()))
