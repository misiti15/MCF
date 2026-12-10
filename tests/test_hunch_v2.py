"""HUNCH-V2 (owner 12-09 "make it happen"): the CMB2 next-bar guesser. Synthetic data only. Research only: Hunch never
places orders. Educational only - not financial advice."""
import numpy as np
import pandas as pd
import pytest

from mcf.hunch import data as D
from mcf.hunch import live as LV
from mcf.hunch import v2 as V2

from tests.test_hunch import DATES, _fake_bars, _minutes, _seed_model, cache  # noqa: F401  (fixture reuse)

SYMS = ["SPY", "QQQ", "SMH", "IBIT", "AAPL", "TQQQ", "SOXS"]
LONG = [str(d.date()) for d in pd.bdate_range("2026-02-02", periods=24)]


@pytest.fixture(scope="module")
def model():
    m = V2.load()
    assert m is not None, "research/hunch/v2_1209/model/hunch_v2.npz missing"
    return m


@pytest.fixture(scope="module")
def m1_long():
    return {s: _minutes(LONG, seed=10 + i, start=50 + 20 * i) for i, s in enumerate(SYMS)}


def _rows(m1, day):
    p = D.build_panel(SYMS, loader=lambda s: m1[s])
    p = p[(p["date"].astype(str) == day) & p["b"].between(D.GUESS_FIRST, D.GUESS_LAST) & (p["filled"] == 0)]
    return p.reset_index(drop=True)


def test_model_file_matches_the_universe_and_inputs(model):
    uni = [x.strip() for x in open(D.ROOT / "research" / "hunch" / "universe200.txt") if x.strip() and not x.startswith("#")]
    assert model.symbols == uni and model.name == V2.NAME == "v2-cmb2"
    assert len(V2.MICRO_FEATURES) == 43 and len(V2.CTX_FEATURES) == 60


def test_v2_guesses_are_probabilities(model, m1_long):
    day = LONG[-1]
    rows = _rows(m1_long, day)
    p = V2.predict(model, V2.panel_bars3(m1_long), m1_long, rows)
    assert len(p) == len(rows) > 0 and np.isfinite(p).all() and ((p > 0) & (p < 1)).all()
    assert p.std() > 0  # it reacts to the inputs


def test_v2_never_looks_ahead(model, m1_long):
    """The guess for bar b must not change when every 1-min bar after bar b's close is removed."""
    day, cut_b = LONG[-1], 60
    cut = pd.Timestamp(f"{day} 09:30", tz=D.TZ) + pd.Timedelta(minutes=3 * (cut_b + 1))  # bar 60's close
    full_rows = _rows(m1_long, day)
    p_full = V2.predict(model, V2.panel_bars3(m1_long), m1_long, full_rows)
    m1_cut = {s: m[m.index < cut] for s, m in m1_long.items()}  # 1-min bars are start-stamped: < close = closed
    cut_rows = _rows(m1_cut, day)
    cut_rows = cut_rows[cut_rows["b"] <= cut_b].reset_index(drop=True)
    p_cut = V2.predict(model, V2.panel_bars3(m1_cut), m1_cut, cut_rows)
    a = pd.Series(p_full, index=pd.MultiIndex.from_frame(full_rows[["symbol", "b"]]))
    b = pd.Series(p_cut, index=pd.MultiIndex.from_frame(cut_rows[["symbol", "b"]]))
    assert len(b) > 100
    np.testing.assert_allclose(a.loc[b.index].to_numpy(), b.to_numpy(), rtol=0, atol=1e-9)


def test_topk_mask_picks_the_most_confident_per_bar():
    p = np.array([0.5, 0.9, 0.2, 0.55, np.nan, 0.6, 0.45, 0.1])
    bar = np.array([1, 1, 1, 1, 1, 2, 2, 2])
    m = V2.topk_mask(p, bar, k=2)
    assert m.tolist() == [False, True, True, False, False, True, False, True]


def test_live_rows_carry_the_v2_guess_and_model_field(cache, tmp_path, monkeypatch):  # noqa: F811
    seed = _seed_model(cache, tmp_path, monkeypatch)
    model = LV.load_model(seed)
    day = DATES[-1]
    out = {}
    for choice in ("v2", "v1"):
        t = {"now": pd.Timestamp(f"{day} 15:20:00", tz=D.TZ)}

        def sleep(sec, t=t):
            t["now"] += pd.Timedelta(seconds=max(sec, 1))

        state = tmp_path / f"state_{choice}"
        why = LV.run_live(state, seed, bars=_fake_bars(cache, model["symbols"]), clock=lambda t=t: t["now"],
                          sleep=sleep, max_minutes=1000, model_choice=choice)
        assert why == "day complete"
        out[choice] = pd.read_csv(state / "guesses" / f"{day}.csv")
        assert "| v2 |" in (state / "scoreboard.md").read_text().replace("| v2 | v2 top-40 |", "| v2 |")
    g2, g1 = out["v2"], out["v1"]
    assert (g2["model"] == "v2-cmb2").all() and (g1["model"] == "v1").all()
    assert g2["p_v2"].notna().all() and g1["p_v2"].isna().all() and g1["hit_v2"].isna().all()
    sc = g2[g2["outcome"].notna()]
    assert sc["hit_v2"].notna().all() and set(sc["hit_v2"].unique()) <= {0.0, 1.0}
    # v1 learners are untouched by the switch: same guesses either way
    k = ["b", "symbol"]
    pd.testing.assert_frame_equal(g2.set_index(k)[["p_pooled", "p_own"]], g1.set_index(k)[["p_pooled", "p_own"]])
    for c in LV.GUESS_COLS:  # log format: every v1 column is still there, v2 columns appended
        assert c in g2.columns


def test_use_v2_switch(monkeypatch):
    monkeypatch.delenv("MCF_HUNCH_MODEL", raising=False)
    assert LV.use_v2() and LV.use_v2("v2") and not LV.use_v2("v1")
    monkeypatch.setenv("MCF_HUNCH_MODEL", "v1")
    assert not LV.use_v2() and LV.use_v2("v2")
