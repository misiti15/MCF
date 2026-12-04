# WORKBENCH VARIANT NS1-rsidip-rsi5pop-long-WB1 (research only, not enabled in any account)
# parent: NS1-rsidip-rsi5pop-long (research/owner1008/NS1-rsidip-rsi5pop-long.py); WB-TOP30-1204 copy, parts: entry on the trade side of VWAP (short below VWAP; long above); 2026-12-04
# Next: scored under docs/RESEARCH_RULES.md (split check + 2-year backtest). Educational only - not financial advice.
"""NS1-rsidip-rsi5pop-long - owner-directed setup 2026-10-08 from the 'obvious metrics before big moves' scan (research/owner1008).
Side long, exit t05s1 (R = 0.25 x daily ATR, exit by 15:55). Indicators on 5-minute bars.
Train/valid only (scan.csv); PROBATION in the primary account at the owner's request. Educational only - not financial advice."""
import numpy as np

SIDE = "long"
GEOM = "t05s1"
LAYERS = ['RSI(14) drops below 40 on this bar', 'RSI(5) >= 80 (sharp short-term pop)', 'stock up > 2% from the open', '09:50-11:30 ET']


def mask(df) -> np.ndarray:
    def col(k):
        return df[k].to_numpy(dtype=float)

    def prev(k):
        x = col(k)
        p = np.r_[np.nan, x[:-1]]
        if "symbol" in df and "date" in df:     # offline frames hold many symbol-days: no carry-over
            key = df["symbol"].astype(str).to_numpy() + "|" + df["date"].astype(str).to_numpy()
            p[np.r_[True, key[1:] != key[:-1]]] = np.nan
        return p

    rsi, rsi5, fromOpen = col("rsi"), col("rsi5"), col("fromOpen")
    sma50, vwap, tod = col("sma50_dist_pct"), col("vwapDistPct"), col("tod")
    with np.errstate(invalid="ignore"):
        return (rsi <= 40) & (prev('rsi') > 40) & (rsi5 >= 80) & (fromOpen > 2) & (tod >= 950) & (tod <= 1130)


import numpy as np  # noqa: E402 (Workbench layer)


# ---- Workbench layer (NS1-rsidip-rsi5pop-long-WB1, WB-TOP30-1204; added by hand: the spawn CLI cannot express a new gate layer) ----
def _wb_dow(df):
    import pandas as _wb_pd
    if "date" in df:
        return _wb_pd.to_datetime(df["date"]).dt.dayofweek.to_numpy()
    return _wb_pd.DatetimeIndex(df.index).dayofweek.to_numpy()


def _wb_ind(df, name):
    from mcf.research.arena.indicators import compute as _wb_compute
    return _wb_compute(df, names=[name], context=False)[name].to_numpy(dtype=np.float32).astype(float)


_wb_parent_mask = mask


def mask(df):
    m = np.asarray(_wb_parent_mask(df), dtype=bool)
    with np.errstate(invalid="ignore"):
        m &= (_wb_ind(df, "vwap_atr") > 0.0)
    return m


LAYERS = list(globals().get("LAYERS", [])) + ['new layer: vwap_atr > 0.0']
