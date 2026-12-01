"""Half-day handling of the compass_gate and late_turn forward shadows (owner COMPASS-HALF 2026-12-01: half days are
excluded from the compass_gate score; bars capped at the exchange close). Synthetic sessions, offline (the close is
injected or comes from the offline early-close list). Educational only - not financial advice."""
import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd

FWD = Path(__file__).resolve().parents[1] / "research" / "forward"
TZ = "America/New_York"


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


CG = _load("compass_gate_shadow_t", FWD / "compass_gate" / "shadow.py")
LT = _load("late_turn_shadow_t", FWD / "late_turn" / "shadow.py")
HALF = lambda d: 780       # noqa: E731  a 13:00 close
FULL = lambda d: 960       # noqa: E731


def _bars(day, path, start="09:30"):
    c = np.asarray(path, dtype=float)
    o = np.r_[c[0], c[:-1]]
    idx = pd.date_range(f"{day} {start}", periods=len(c), freq="1min", tz=TZ)
    return pd.DataFrame({"open": o, "high": np.maximum(o, c) * 1.0001, "low": np.minimum(o, c) * 0.9999, "close": c,
                         "volume": 1000.0}, index=idx)


# ------------------------------------------------------------------------------------------------ compass_gate
def test_compass_pack_capped_at_half_day_close():
    b = _bars("2026-12-24", np.full(390, 100.0))                       # Alpaca prints until 16:00 on a half day
    x = b.assign(symbol="SPY", ts=b.index.tz_convert("UTC")).reset_index(drop=True)
    half = CG.to_rth(x, "2026-12-24", close_for=HALF)["SPY"]
    full = CG.to_rth(x, "2026-12-23", close_for=FULL)["SPY"]
    assert len(half) == 210 and half.index.max().strftime("%H:%M") == "12:59"
    assert len(full) == 390 and full.index.max().strftime("%H:%M") == "15:59"


def test_compass_half_day_flag_offline():
    assert CG.is_half_day("2026-11-27") is True                        # offline early-close list
    assert CG.is_half_day("2026-11-30") is False
    assert CG.is_half_day("2026-12-24", close_for=HALF) is True


def test_compass_score_excludes_half_days(tmp_path, monkeypatch):
    days = pd.DataFrame({"date": ["2026-11-24", "2026-11-27"], "marks": 25, "recorded": 25, "recomputed": 0,
                         "source_mismatch": "0/0", "first_confirm": ["10:00 UP-confirmed"] * 2, "timeline": "",
                         "trades": 2, "blocked": 1, "blocked_R": [-1.0, -5.0],
                         "status": ["done", "half day: excluded from score (done)"], "frozen": "2026-11-19"})
    fwd = pd.DataFrame({"date": ["2026-11-24", "2026-11-24", "2026-11-27", "2026-11-27"],
                        "account": "primary", "setup": "S-x", "family": "S", "trade_id": [1, 2, 3, 4], "symbol": "AAA",
                        "side": -1, "blocked": [1, 0, 1, 0], "R": [-1.0, 0.5, -5.0, 2.0]})
    monkeypatch.setattr(CG, "DAYS", tmp_path / "days.csv")
    monkeypatch.setattr(CG, "OUT", tmp_path / "forward.csv")
    days.to_csv(CG.DAYS, index=False)
    fwd.to_csv(CG.OUT, index=False)
    out = CG.score(start="2026-11-20")
    assert out["sessions"] == 1 and out["trades"] == 2 and out["blocked"] == 1 and out["blocked_sum_R"] == -1.0


# ------------------------------------------------------------------------------------------------ late_turn
def _late_turn_path(n=390):
    p = np.full(390, 600.0)
    p[85:95] = np.linspace(600.0, 598.2, 10)
    p[95:110] = np.linspace(598.2, 600.6, 15)
    p[110:] = 600.6 * (1 + np.linspace(0, 0.002, 280))
    return p[:n]


def test_late_turn_cap_drops_after_hours_and_keeps_the_trade():
    spy = _late_turn_path()
    spy[210:] = 560.0                                                  # junk after-hours prints after the 13:00 close
    spxl = 150 * (1 + 3 * (spy / spy[0] - 1))
    sb, xb = LT.cap_day(_bars("2026-12-24", spy), "2026-12-24", HALF), LT.cap_day(_bars("2026-12-24", spxl), "2026-12-24", HALF)
    assert len(sb) == 210 and sb.index.max().strftime("%H:%M") == "12:59"
    half = LT.evaluate(LT.grid(sb), LT.grid(xb), close=780)
    clean = _late_turn_path()
    reg = LT.evaluate(LT.grid(_bars("2026-12-23", clean)), LT.grid(_bars("2026-12-23", 150 * (1 + 3 * (clean / clean[0] - 1)))))
    assert half["status"] == "done" and half["exit_time"] == "12:50" and half["R_after_costs"] == reg["R_after_costs"]


def test_late_turn_session_length_uses_the_close():
    assert LT.session_bars("2026-12-24", HALF) == 210 and LT.session_bars("2026-12-23", FULL) == 390
    assert LT.session_bars("2026-11-27") == 210                         # offline early-close list


def test_late_turn_exit_never_after_an_early_close():
    p = _late_turn_path()
    spxl = 150 * (1 + 3 * (p / p[0] - 1))
    out = LT.evaluate(LT.grid(_bars("2026-12-24", p[:180])), LT.grid(_bars("2026-12-24", spxl[:180])), close=750)
    assert out["status"] == "done" and out["exit_time"] == "12:30"     # a hypothetical 12:30 close exits at its last bar
