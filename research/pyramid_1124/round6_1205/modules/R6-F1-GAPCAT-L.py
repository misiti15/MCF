"""Pyramid round 6 census config F1-GAPCAT-L (long) - PREREG.md section 3. Research module (lab format): mask over the 5-minute
lab frame + the round-6 census helper columns (r6lib.add_cols: pd_*, nr7, sec_ret3, fp10, rv10, rv15, bo_seen, bd_seen,
is_etf). Educational only - not financial advice."""
import numpy as np
from mcf.research.arena.indicators import compute

SIDE = 'long'
GEOM = 'holdtr'
WINDOW = (1000, 1045)
COND = '(gap_atr>=1.0)&(pd_range_atr<=1.0)&(np.abs(pd_ret_atr)<=0.7)&(rv10>=3)&(new_hod==1)&(vwap_atr>0)'
IND = ['or_high_dist_atr', 'or_low_dist_atr', 'vwap_side_bars', 'new_lod', 'rvol_day', 'vwap_atr', 'fromOpen_atr', 'day_pos', 'from_pc_atr', 'gap_atr', 'new_hod', 'bar_range_atr', 'ret1', 'ret3', 'dist_hod_atr', 'dist_lod_atr']
FRAME = ["atr_d", "close", "sec_fo", "gap", "fromOpen", "volumeRatio", "dist_pdh_atr", "dist_pdl_atr", "spy_fo"]
CENSUS = ["pcorr60", "prehol", "sec_gap", "hi120", "lo120", "fomc", "rv950", "tom", "pd3_ret_atr", "is_ix", "is_lev", "pd_ret_atr", "pd_range_atr", "pd_rvol", "pd_clpos", "nr7", "sec_ret3", "fp10", "rv10", "rv15", "bo_seen", "bd_seen", "is_etf"]


def mask(df) -> np.ndarray:
    need = [n for n in IND if n in COND]
    x = compute(df, names=need, context=False) if need else None
    env = {"np": np}
    for n in need:
        env[n] = x[n].to_numpy(dtype=float)
    for n in FRAME + CENSUS:
        if n in COND and n not in env:
            env[n] = df[n].to_numpy(dtype=float) if n in df.columns else np.full(len(df), np.nan)
    if "is_lev" in env:
        env["is_lev"] = env["is_lev"] > 0.5
    if "is_ix" in env:
        env["is_ix"] = env["is_ix"] > 0.5
    if "is_etf" in env and "is_etf==0" not in COND:
        env["is_etf"] = env["is_etf"] > 0.5
    tod = df["tod"].to_numpy(dtype=float)
    with np.errstate(invalid="ignore"):
        m = (tod >= WINDOW[0]) & (tod <= WINDOW[1]) & eval(COND, env)
    return np.asarray(m, dtype=bool)
