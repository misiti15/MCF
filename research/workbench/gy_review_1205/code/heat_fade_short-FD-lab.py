"""Lab-frame wrapper of heat_fade_short-FD (GY-REVIEW 1205 step-3 screen only; never deployed).
Same formula as research/bdi/fullday/heat_fade_short-FD.py (regime_9 weights, SHORT_AT -11.3, gate fo-, k_cost 8,
window 09:50-15:00), evaluated on the history2y lab frame's heat components instead of the live 5-minute heat_frame.
HeatStrategy live: first qualifying 5-minute bar per symbol-day, stop 1R, target 1R, R = 0.25 x daily ATR (t1s1).
Educational only - not financial advice."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _regime_common import regime_score

SIDE = "short"
GEOM = "t1s1"
W = {'rsiHeat': 1, 'priceActionHeat': 1, 'momentumHeat': -1, 'vwapHeat': -1}
SHORT_AT = -11.3


def mask(df):
    s = regime_score(df, "short", W, 950, 1500, gate='fo-', k_cost=8.0, use_heat=False)
    with np.errstate(invalid="ignore"):
        return np.asarray(s <= SHORT_AT, bool)
