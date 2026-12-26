"""Fault 10: the seat's own mask, exit GEOM "S" with a stop that is never usable."""
import importlib.util
from pathlib import Path

import mcf

_p = Path(mcf.__file__).resolve().parents[1] / "research/ultimate_1119/modules/ULT-09-failed-vwap-reclaim-short.py"
_s = importlib.util.spec_from_file_location("ult09_base", _p)
_m = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_m)
SIDE, GEOM, LAYERS, mask = _m.SIDE, "S", _m.LAYERS, _m.mask


def stop_price(f, i):
    return float("nan")
