"""B27 panel loader helpers (data access only: no beta statistics, no outcomes). Panels are built by build_panel.py into $B27_DATA/panel.

Bar clock. Bar k STARTS at 09:30 + 5k minutes and its close is the price at 09:30 + 5(k+1) minutes. All returns here use bar CLOSES,
so a clock time is named by the bar that ENDS at it:
    price at 09:50 = close of bar 3  (K0950)      price at 11:00 = close of bar 17 (K1100)      price at 15:55 = close of bar 76 (K1555)
So the 09:50-11:00 window is ret(z, K0950, K1100) and holds the 14 five-minute returns of bars 4..17; the afternoon 11:00-15:55 is
ret(z, K1100, K1555), bars 18..76 (59 returns). Nothing before the 09:50 price is used by these helpers unless asked for by index.
Source label for anything computed from these panels: "2-year history bars". Self-test: B27_DATA=<dir> python panel_lib.py
Educational only - not financial advice."""
import glob, os
import numpy as np, pandas as pd
DATA = os.environ.get("B27_DATA", ""); LOCK_A, LOCK_B = "2024-11-01", "2025-02-28"
K0950, K1100, K1555, NBAR = 3, 17, 76, 78
HALF = {"2025-07-03", "2025-11-28", "2025-12-24", "2026-11-27", "2026-12-24"}   # 13:00 closes
CUT = {"2026-12-02", "2026-12-15"}                                                # stored 1-minute files stop early (see results/panel_notes.md)

def bar_ending(hhmm: str) -> int:
    """Index of the 5-minute bar whose CLOSE is at clock time hhmm (ET): '09:50' -> 3, '11:00' -> 17, '15:55' -> 76, '16:00' -> 77."""
    h, m = map(int, hhmm.split(":")); q = h * 60 + m - 570
    if q % 5 or not 5 <= q <= 390: raise ValueError(f"{hhmm} is not a 5-minute bar close between 09:35 and 16:00")
    return q // 5 - 1

def bar_starting(hhmm: str) -> int:
    """Index of the 5-minute bar that STARTS at clock time hhmm (ET): '09:30' -> 0, '09:50' -> 4, '11:00' -> 18, '15:55' -> 77."""
    h, m = map(int, hhmm.split(":")); q = h * 60 + m - 570
    if q % 5 or not 0 <= q <= 385: raise ValueError(f"{hhmm} is not a 5-minute bar start between 09:30 and 15:55")
    return q // 5

def sessions(full_only: bool = True) -> list[str]:
    """Built sessions, oldest first. full_only drops the half days and the cut-short files (HALF, CUT)."""
    d = [os.path.basename(f)[:-4] for f in sorted(glob.glob(DATA + "/panel/*.npz")) if ".tmp" not in f]
    return [x for x in d if not (full_only and (x in HALF or x in CUT))]

def load(day: str) -> dict:
    """One session as a dict of arrays (fields: see build_panel.py). Adds 'day'. Refuses the locked block."""
    assert not (LOCK_A <= day <= LOCK_B), "locked block 2024-11-01..2025-02-28 is never read"
    z = np.load(f"{DATA}/panel/{day}.npz"); out = {k: z[k] for k in z.files}; out["day"] = day
    assert str(out["prev"]) < day and str(out["d_dates"][-1]) == str(out["prev"])        # daily history ends before the session
    return out

def spy_index(z: dict) -> int:
    return int(np.flatnonzero(z["sym"] == "SPY")[0])

def closes(z: dict, fill: bool = True) -> np.ndarray:
    """[n x 78] bar closes. fill=True carries the last print forward (NaN before the symbol's first print of the day);
    fill=False leaves NaN in every bar with no print."""
    c = z["c"].astype(float); return pd.DataFrame(c).ffill(axis=1).to_numpy() if fill else c

def ret(z: dict, a: int, b: int, fill: bool = True) -> np.ndarray:
    """[n] simple return from the CLOSE of bar a to the CLOSE of bar b (a < b), e.g. ret(z, K0950, K1100).
    fill=True uses the last print at or before each close; fill=False needs a print in both bars. NaN if either price is missing."""
    assert 0 <= a < b < NBAR; c = closes(z, fill); return c[:, b] / c[:, a] - 1

def bar_returns(z: dict, a: int, b: int, fill: bool = True, log: bool = False) -> np.ndarray:
    """[n x (b - a)] close-to-close returns of bars a+1..b (column j = bar a+1+j), e.g. bar_returns(z, K0950, K1100) = the 14 bars
    of 09:50-11:00. fill=True: a bar with no print has return 0 (stale price) once the symbol has printed; fill=False: NaN there.
    log=True gives log returns (they add up to the log of 1 + ret(z, a, b))."""
    assert 0 <= a < b < NBAR; c = closes(z, fill)[:, a:b + 1]; r = c[:, 1:] / c[:, :-1]
    return np.log(r) if log else r - 1

def daily_beta(z: dict, n: int = 20, min_obs: int | None = None, drop_big: bool = False) -> tuple[np.ndarray, np.ndarray]:
    """Daily beta to SPY on the last n sessions BEFORE this one: the least-squares slope (with intercept) of the symbol's daily
    close-to-close returns on SPY's, over the last n columns of d_ret / d_spy, using only dates where both exist.
    Returns (beta [n symbols], observations used [n symbols]); beta is NaN below min_obs (default: max(10, n // 2)).
    drop_big=True leaves out the symbol's returns with |r| > 50% (the d_big flag). No clipping. No look-ahead: every column is
    dated before the session (asserted in load). The packs hold about 54 prior sessions at most, so n = 60 uses what is there."""
    assert 2 <= n <= z["d_ret"].shape[1]; m = max(10, n // 2) if min_obs is None else min_obs
    y = z["d_ret"][:, -n:].astype(float); x = np.broadcast_to(z["d_spy"][-n:].astype(float), y.shape)
    ok = np.isfinite(y) & np.isfinite(x)
    if drop_big: ok &= ~(np.abs(np.where(ok, y, 0)) > .5)
    k = ok.sum(1); kk = np.maximum(k, 1); Y, X = np.where(ok, y, 0), np.where(ok, x, 0)
    sxy = (X * Y).sum(1) - X.sum(1) * Y.sum(1) / kk; sxx = (X * X).sum(1) - X.sum(1) ** 2 / kk
    with np.errstate(invalid="ignore", divide="ignore"): b = np.where((k >= m) & (sxx > 0), sxy / sxx, np.nan)
    return b, k

def selftest(days=("2024-10-15", "2025-09-10", "2026-12-30")) -> None:
    """Tiny self-test on 3 sessions: clock, returns, daily beta against numpy's own fit, alignment of the daily history."""
    assert (bar_ending("09:50"), bar_ending("11:00"), bar_ending("15:55")) == (K0950, K1100, K1555) == (3, 17, 76)
    assert (bar_starting("09:50"), bar_starting("11:00"), bar_starting("15:55")) == (4, 18, 77)
    S = sessions(full_only=False); rng = np.random.default_rng(0)
    for d in days:
        z = load(d); i = spy_index(z); n = len(z["sym"]); c = closes(z)
        assert z["c"].shape == (n, NBAR) and z["d_ret"].shape == (n, 60) and z["d_spy"].shape == (60,)
        dd = z["d_dates"]; real = dd[dd != ""]; assert list(real) == sorted(real) and real[-1] < d and np.array_equal(z["d_spy"], z["d_ret"][i], equal_nan=True)
        assert not any(LOCK_A <= x <= LOCK_B for x in real)
        # returns: by hand for SPY, and 5-minute returns compound to the window return
        assert np.isclose(ret(z, K0950, K1100)[i], float(z["c"][i, 17]) / float(z["c"][i, 3]) - 1)
        w = ret(z, K0950, K1555); br = bar_returns(z, K0950, K1555); ok = np.isfinite(w); assert br.shape == (n, 73)
        assert np.allclose(np.prod(1 + br[ok], 1) - 1, w[ok], atol=1e-6) and np.allclose(bar_returns(z, K0950, K1555, log=True)[ok].sum(1), np.log1p(w[ok]), atol=1e-6)
        assert np.isnan(bar_returns(z, 0, 77, fill=False)).sum() >= np.isnan(bar_returns(z, 0, 77)).sum()
        # daily beta: SPY on itself is 1; random symbols match numpy.polyfit on the same pairs
        for N in (20, 40, 60):
            b, k = daily_beta(z, N); assert abs(b[i] - 1) < 1e-6 and k.max() <= N
            for j in rng.choice(n, 25, replace=False):
                y, x = z["d_ret"][j, -N:].astype(float), z["d_spy"][-N:].astype(float); q = np.isfinite(y) & np.isfinite(x)
                if q.sum() >= max(10, N // 2): assert np.isclose(b[j], np.polyfit(x[q], y[q], 1)[0], rtol=1e-5, atol=1e-7), (d, z["sym"][j], N)
                else: assert np.isnan(b[j])
        # alignment: the next session's last daily return is this session's close over its previous close (official close vs last 1-min print)
        nx = load(S[S.index(d) + 1]); assert str(nx["prev"]) == d
        a = pd.Series(c[:, 77] / z["pc"] - 1, z["sym"]); e = pd.Series(nx["d_ret"][:, -1], nx["sym"]); t = pd.concat([a, e], axis=1).dropna()
        gap = (t[0] - t[1]).abs(); assert gap.median() < 2e-3 and len(t) > 500, (d, gap.median())
        print(f"{d}: n={n}, daily dates {len(real)} ({real[0]}..{real[-1]}), beta20 median {np.nanmedian(daily_beta(z, 20)[0]):.2f}, "
              f"next-session check on {len(t)} symbols: median |diff| {gap.median() * 1e4:.1f} bp  OK")
    print("self-test passed")

if __name__ == "__main__":
    selftest()
