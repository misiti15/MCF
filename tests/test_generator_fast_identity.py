"""ACCEL-K12 (owner 2026-12-24): the generator speed-up (K1 compiled first-hit pass + K2 integer date codes) must give
exactly the picks of the old generator on a fixed input. Oracle = the old path first_rows(spec_mask_idx).
Educational only - not financial advice."""
import numpy as np
import pandas as pd
import pytest

from mcf.research.generator import screen as S
from mcf.research.generator.spec import ADV_FLOORS, CONTEXT, IND, WINDOWS, Spec


class _P:
    """Fixed synthetic panel: contiguous symbol-days, ascending tod, float16 features with NaN holes."""

    def __init__(self, n=120_000, seed=0):
        rng = np.random.default_rng(seed)
        self.n = n
        self.sd = np.sort(rng.integers(0, n // 40, n)).astype(np.int32)
        _, start = np.unique(self.sd, return_index=True)
        tod = np.empty(n, np.int16)
        bounds = list(start) + [n]
        for a, b in zip(bounds[:-1], bounds[1:]):
            tod[a:b] = np.sort(rng.integers(950, 1501, b - a))
        self.a = {"tod": tod, "adv20": rng.choice(np.array(ADV_FLOORS + (5e8,), np.float32), n)}
        self.feats = ["rsi5", "gap", "x3"]
        for k in self.feats:
            v = rng.normal(0, 30, n).astype(np.float16)
            v[rng.random(n) < 0.05] = np.nan
            self.a[k] = v
        self.ctx = sorted(CONTEXT)[0]
        self.a[self.ctx] = rng.normal(0, 1, n).astype(np.float16)
        for side in ("long", "short"):
            for g in ("t1s1", "hold"):
                r = rng.normal(0.01, 1, n).astype(np.float32)
                r[rng.random(n) < 0.01] = np.nan
                self.a[f"r_{side}_{g}"] = r
        nday = int(self.sd.max()) // 5 + 1
        self.day = (self.sd // 5).astype(np.int32)
        self.split = (self.day >= nday * 0.6).astype(np.int8)
        self.day_regime = rng.integers(0, 3, nday).astype(np.int8)
        self.n_days, self.n_days_split = nday, [int(nday * 0.6), nday - int(nday * 0.6)]

    def control(self, out, idx):
        return np.zeros(len(idx))


def _specs(P, k=400, seed=1):
    rng = np.random.default_rng(seed)
    ops = ("<=", "<", ">=", ">", "==")
    out = []
    for _ in range(k):
        conds = [(P.ctx, ops[rng.integers(5)], float(np.round(rng.normal(), 2)))]
        for f in rng.choice(P.feats, rng.integers(0, 4), replace=False):
            conds.append((str(f), ops[rng.integers(4)], float(np.round(rng.normal(0, 30), 3))))
        out.append(Spec(str(rng.choice(["long", "short"])), str(rng.choice(list(WINDOWS))),
                        str(rng.choice(["t1s1", "hold"])), float(rng.choice(ADV_FLOORS)), conds))
    return out


def _old(P, spec):
    return S.first_rows(P.sd, S.spec_mask_idx(P, spec))


@pytest.fixture(autouse=True)
def _no_recent(monkeypatch):
    monkeypatch.setattr(S, "recent_stats", lambda P, day: {})


def test_first_hits_identical_to_old_path():
    P = _P()
    for sp in _specs(P):
        ref, got = _old(P, sp), S.spec_first_idx(P, sp)
        assert ref.dtype == got.dtype and np.array_equal(ref, got), sp


def _run(P, specs, monkeypatch, fast: bool):
    if not fast:
        monkeypatch.setattr(S, "spec_first_idx", _old)
    res = S.screen(P, specs, workers=1, log=lambda *a: None)
    ranked = S.rank(res)
    byk = {s.key(): s for s in specs}
    picks = S.pick(P, byk, ranked, 10, {}, {}, log=lambda *a: None, min_long=5)
    monkeypatch.undo()
    monkeypatch.setattr(S, "recent_stats", lambda P, day: {})
    return res, ranked, picks


def test_picks_identical_to_current_generator(monkeypatch):
    P_old, P_new = _P(seed=5), _P(seed=5)
    specs = _specs(P_old, 300, seed=9)
    res_o, rk_o, pk_o = _run(P_old, specs, monkeypatch, fast=False)
    res_n, rk_n, pk_n = _run(P_new, specs, monkeypatch, fast=True)
    assert res_o == res_n
    assert [r["key"] for r in rk_o] == [r["key"] for r in rk_n]
    assert len(pk_o) > 0
    strip = lambda p: {k: v for k, v in p.items() if k != "_keys"}
    assert [strip(p) for p in pk_o] == [strip(p) for p in pk_n]
    assert all(np.array_equal(a["_keys"], b["_keys"]) for a, b in zip(pk_o, pk_n))


def test_memory_guard_falls_back_to_old_path(monkeypatch):
    P = _P(seed=2)
    monkeypatch.setenv("MCF_GEN_FAST_MAX_MB", "0")
    sp = _specs(P, 30, seed=3)
    for s in sp:
        assert np.array_equal(S.spec_first_idx(P, s), _old(P, s))
    assert P.__dict__.get("_winidx", {}) == {} and P.__dict__.get("_winidx_refused")


def test_switch_off(monkeypatch):
    P = _P(seed=4)
    monkeypatch.setenv("MCF_GEN_FAST_SCREEN", "0")
    for s in _specs(P, 20, seed=6):
        assert np.array_equal(S.spec_first_idx(P, s), _old(P, s))
    assert P.__dict__.get("_winidx", {}) == {}


def test_k2_segment_codes_identical():
    """K2: integer factor codes give the same symbol-day segment starts and yyyymmdd ints as the old string keys."""
    rng = np.random.default_rng(0)
    sym = np.sort(rng.choice(["AAA", "BB", "C", "DDDD"], 5000))
    date = pd.to_datetime(rng.choice(pd.bdate_range("2025-01-02", periods=40).to_numpy(), 5000)).date
    P = pd.DataFrame({"symbol": sym, "date": date}).sort_values(["symbol", "date"], kind="mergesort").reset_index(drop=True)
    seg = pd.MultiIndex.from_arrays([P["symbol"].to_numpy(), pd.Index(P["date"]).astype(str)]).factorize()[0]
    old = np.r_[True, seg[1:] != seg[:-1]]
    sc, dc = pd.factorize(P["symbol"].to_numpy())[0], pd.factorize(P["date"].to_numpy())[0]
    new = np.r_[True, (sc[1:] != sc[:-1]) | (dc[1:] != dc[:-1])]
    assert np.array_equal(old, new)
    d_old = pd.to_datetime(pd.Series(P["date"].to_numpy()).astype(str)).dt.strftime("%Y%m%d").astype(np.int32)
    codes, du = pd.factorize(P["date"].to_numpy())
    dv = np.array([d.year * 10000 + d.month * 100 + d.day for d in du], np.int32)
    assert np.array_equal(d_old.to_numpy(), dv[codes])
