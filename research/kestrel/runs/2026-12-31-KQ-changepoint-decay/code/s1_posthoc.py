"""KQ-07 skeptic 1, check 3 - POST HOC, in no bar, cannot change a grade: is bar (a)'s winner (B-ROLL10, a level
rule) winning because rolling beats sequential, or because the registered worlds tell a level rule the true level?
Educational only - not financial advice.

Source: Live (paper run 1), R after LR8 costs, redraws of the 40 pre-ARENA sessions (2026-10-06..12-01; DEV rule
changes 10-20 / 10-23 latch, 10-30 cost filter, 11-12 LR8, 11-17 half-size lots, 11-19 EXIT100, 11-20 FOOTRACE-EXIT,
11-23 burst brake) of 42 surviving arena setups. DEV rows only (asserted). 10% false-alarm rate per 30 active sessions,
-0.40R step at session 26, same seeds and estimators as PREREG 3.

POST HOC configurations counted: 7
  5 = the level baselines (B-ROLL5 / 10 / 20, B-CUM, B-FOOT) re-thresholded in OWN-LEVEL worlds (no centring: every
      series keeps its own DEV mean, as a live monitor sees it). Shift-invariant rules are unchanged by construction.
  2 = a level CUSUM given the same information as the level rule, registered (centred) worlds:
      S1-CUS-L-k000 / k025: S_t = max(0, S_{t-1} - w_t / sd(w_1..w_t) - k), S_15 = 0.
Pick rule as PREREG 3 / 6: lowest RMD20 on SELECT worlds among configurations whose per-series CONFIRM p90 <= 25%.
Run: PYTHONDONTWRITEBYTECODE=1 python3 code/s1_posthoc.py -> results/s1_posthoc.json
"""
import json, sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s1_engine as E  # noqa: E402

BASE = ["B-ROLL5", "B-ROLL10", "B-ROLL20", "B-ROLLZ5", "B-ROLLZ10", "B-ROLLZ20", "B-CUM", "B-FOOT"]
OUT = ["A-PH-d025", "A-CUS-S-k025"]
LEV = ["S1-CUS-L-k000", "S1-CUS-L-k025"]
P = E.panel(39)
assert P.session_idx.max() == 39 and (P.arena_era == 0).all()
names, tabs = E.dev_tables(P)


def stats(x, n, cfgs):
    st = E.stats20(x, n, [c for c in cfgs if c not in LEV])
    lev = [c for c in cfgs if c in LEV]
    if lev:
        W = E.clip(x); t1 = np.arange(1, x.shape[1] + 1)
        m = np.cumsum(W, 1) / t1
        sd = np.maximum(np.sqrt(np.maximum(np.cumsum(W * W, 1) - t1 * m * m, 0) / np.maximum(t1 - 1, 1)), 0.10)
        mon = (t1[None, :] >= 16) & (np.cumsum(n, 1) >= 30)
        for c in lev:
            k = 0.0 if c.endswith("k000") else 0.25
            s = np.full(x.shape, -np.inf); acc = np.zeros(len(x))
            for j in range(15, x.shape[1]):
                acc = np.maximum(0, acc - W[:, j] / sd[:, j] - k); s[:, j] = acc
            st[c] = np.where(mon, s, -np.inf)
    return st


def first(st, thr, lo, hi):
    hit = st[:, lo - 1:hi] >= thr
    return np.where(hit.any(1), hit.argmax(1) + lo, 0)


def run(centre, cfgs):
    Dc, Df, Ds, De = E.draws(0, 2000), E.draws(2000, 4000), E.draws(4000, 6000), E.draws(6000, 8000)
    M = {c: [] for c in cfgs}
    for s in names:
        x, n = E.stream(Dc, tabs[s], centre=centre)
        st = stats(x, n, cfgs)
        for c in cfgs:
            M[c].append(st[c][:, 15:45].max(1))
    thr = {c: float(np.quantile(np.concatenate(M[c]), 0.90, method="higher")) for c in cfgs}
    far = {c: [] for c in cfgs}; rmd = {w: {c: [] for c in cfgs} for w in ("SELECT", "EVAL")}
    for s in names:
        x, n = E.stream(Df, tabs[s], centre=centre)
        st = stats(x, n, cfgs)
        for c in cfgs:
            far[c].append(float((st[c][:, 15:45].max(1) >= thr[c]).mean()))
        for w, D in (("SELECT", Ds), ("EVAL", De)):
            x, n = E.stream(D, tabs[s], centre=centre)
            x = x.copy(); x[:, 25:] -= 0.40
            st = stats(x, n, cfgs)
            for c in cfgs:
                early = first(st[c], thr[c], 16, 25) > 0
                f = first(st[c], thr[c], 26, 45)
                rmd[w][c].append(float(np.minimum(np.where(f > 0, f - 25, 20), 20)[~early].mean()))
    A = lambda v: np.array(v)
    return thr, {c: A(v) for c, v in far.items()}, {w: {c: A(v) for c, v in d.items()} for w, d in rmd.items()}


def delta(a, b):
    d = a - b
    bs = d[np.random.default_rng(70901).integers(0, len(d), size=(2000, len(d)))].mean(1)
    return dict(delta=float(d.mean()), lo=float(np.quantile(bs, .025)), hi=float(np.quantile(bs, .975)), n_second_faster=int((d > 0).sum()), n=len(d))


def table(thr, far, rmd, cfgs):
    return {c: dict(threshold=thr[c], far_confirm=float(far[c].mean()), far_series_p90=float(np.quantile(far[c], .9)),
                    far_series_max=float(far[c].max()), uneven=bool(np.quantile(far[c], .9) > .25),
                    rmd20_select=float(rmd["SELECT"][c].mean()), rmd20_eval=float(rmd["EVAL"][c].mean())) for c in cfgs}


out = {"note": "Educational only - not financial advice. POST HOC (7 extra configurations), in no bar. Live, LR8 after costs, 40 pre-ARENA "
               "sessions redrawn, 42 surviving arena setups, 10% rate, -0.40R step at session 26."}
# ---- A. own-level worlds
thr, far, rmd = run(False, BASE + OUT)
T = table(thr, far, rmd, BASE + OUT)
elig = [c for c in BASE if not T[c]["uneven"] and 0.07 <= T[c]["far_confirm"] <= 0.13]
bestb = min(sorted(elig), key=lambda c: T[c]["rmd20_select"])
besto = min(sorted(OUT), key=lambda c: T[c]["rmd20_select"])
out["A_own_level"] = dict(table=T, eligible_baselines=elig, picked_baseline=bestb, picked_outside=besto,
                          delta_eval=delta(rmd["EVAL"][bestb], rmd["EVAL"][besto]),
                          delta_eval_ROLL10_minus_PH_ignoring_unevenness=delta(rmd["EVAL"]["B-ROLL10"], rmd["EVAL"]["A-PH-d025"]))
# ---- B. level CUSUM in the registered (centred) worlds
thr, far, rmd = run(True, ["B-ROLL10", "A-PH-d025"] + LEV)
T = table(thr, far, rmd, ["B-ROLL10", "A-PH-d025"] + LEV)
bl = min(LEV, key=lambda c: T[c]["rmd20_select"])
out["B_level_cusum_centred"] = dict(table=T, picked_level_cusum=bl, delta_eval_ROLL10_minus_levelCUSUM=delta(rmd["EVAL"]["B-ROLL10"], rmd["EVAL"][bl]),
                                    delta_eval_ROLL10_minus_PH=delta(rmd["EVAL"]["B-ROLL10"], rmd["EVAL"]["A-PH-d025"]))
(E.RES / "s1_posthoc.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
