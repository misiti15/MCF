# C5-VWAP config C5-NMW-S-short (F1218 swarm, PREREG.md; ORIGVAR-1218: enabled in Testing C (livelab) from session 2026-12-21). Educational only - not financial advice.
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import vw_lib as L

"""NM1 copy: a7 gap <= -10 trig 1 & fromOpen < 0 & sma20 slope > 0; exit S."""
SIDE = "short"
GEOM = "S"
WINDOW = (1030, 1500)
MIN_ADV = 1_000_000


def mask(df):
    fo, sl = L.col(df, 'fromOpen'), L.col(df, 'sma20_slope_pct')
    with np.errstate(invalid='ignore'):
        m = L.a7(df, 10) & (fo < 0) & (sl > 0)
    tod = L.col(df, 'tod')
    m &= (tod >= WINDOW[0]) & (tod <= WINDOW[1])
    return L.first_hit(m, df)


def stop_price(f, i):
    return L.a7_stop(f, i)
