# WORKBENCH VARIANT CWT09-gapdn-bounce-g10-lowerhalf-short-WB1 (research only, not enabled in any account)
# parent: CWT09-gapdn-bounce-g10-lowerhalf-short (research/bdi/cwt/live/CWT09-gapdn-bounce-g10-lowerhalf-short.py); WB-TOP30-1204 copy, parts: QQQ from open on the trade's side; 2026-12-04
# Next: scored under docs/RESEARCH_RULES.md (split check + 2-year backtest). Educational only - not financial advice.
"""Testing 2 (owner-directed forward test, 2026-10-12): Gap-Down Bounce Rejection Short (10% gap).
Educational only - not financial advice. Did NOT pass the gates (open-history result in verify.json / NOTES.md).

Source: CWT package A, configuration A7 gap<=-10 E=out T2 S guest (id 373), research/bdi/cwt/test_a/.
10:30-15:00: a stock that gapped down 10%+ (no earnings within 4 days) traded back above VWAP during 09:35-10:30; a bounce bar reaches VWAP or the 09:30-10:00 high and closes in its lower half; short, stop at the 09:30-10:30 high, hold to 15:55.
Exit: structural: stop at the 09:30-10:30 high (stop_price), no target, flat 15:55 via LabStrategy. Window in config/account_testing2.yaml: [1030, 1500].
Signal code: cwt_live_lib.py (ports of the scored rules). Parity: verify.py / verify_a.py -> verify.json.
"""
import cwt_live_lib as L

SIDE = "short"
GEOM = "S"
LAYERS = ["A7 gap<=-10 E=out T2 S guest"]


def mask(df):
    return L.a7(df, gap=10, trig=2)


def stop_price(f, i):
    return L.a7_stop(f, i)


import numpy as np  # noqa: E402 (Workbench layer)


# ---- Workbench layer (CWT09-gapdn-bounce-g10-lowerhalf-short-WB1, WB-TOP30-1204; added by hand: the spawn CLI cannot express a new gate layer) ----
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
        m &= ((df["qqq_fo"].to_numpy(dtype=float) if "qqq_fo" in df else np.full(len(df), np.nan)) <= 0.0)
    return m


LAYERS = list(globals().get("LAYERS", [])) + ['new layer: qqq_fo <= 0.0']
