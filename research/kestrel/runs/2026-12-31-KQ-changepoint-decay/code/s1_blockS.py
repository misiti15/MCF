"""KQ-07 skeptic 1, check 2: Block S re-derived from the raw panel with an independent engine (s1_engine.py), DEV
rows only (idx 0..39, 2026-10-06..12-01, all before ARENA 12-02; asserted), and one POST HOC operating point.
Educational only - not financial advice.

Source: Live (paper run 1), R after LR8 costs, redraws of the 40 pre-ARENA sessions of the 42 surviving arena setups.
DEV rule changes inside these sessions (none is "decay"): -2R latch in testing 10-20 / off 10-23, cost filter 10-30,
LR8 booked 11-12, half-size lots 11-17, EXIT100 11-19, FOOTRACE-EXIT 11-20, burst brake 11-23.

  REG     registered worlds (each series centred on its DEV mean + 0.10R): CAL thresholds, CONFIRM false-alarm rate,
          EVAL RMD20 at the -0.40R step from session 26, Delta of the picked pair and against the anchor.
  POSTHOC "own level" worlds: the same draws WITHOUT centring (each series keeps its own DEV mean, which is what a
          live monitor sees). Only level rules can change; counted as 1 extra configuration (B-ROLL10 re-thresholded),
          in no bar, cannot change a grade.
Run: PYTHONDONTWRITEBYTECODE=1 python3 code/s1_blockS.py  -> results/s1_blockS.json
"""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s1_engine as E  # noqa: E402

CFG = ["B-ROLL10", "B-ROLLZ10", "A-PH-d025", "A-CUS-S-k025", "B-BOC-l60-L10"]
P = E.panel(39)
assert P.session_idx.max() == 39 and P.date.max() <= "2026-12-01" and (P.arena_era == 0).all()
names, tabs = E.dev_tables(P)
assert len(names) == 42 and names[0] == "CWT05-flush-m05-v3-long"
frozen = E.thresholds()


def first_alarm(st, thr, lo, hi):
    """first session (1-based) in lo..hi with stat >= thr, 0 if none"""
    hit = st[:, lo - 1:hi] >= thr
    return np.where(hit.any(1), hit.argmax(1) + lo, 0)


def run(centre, cfgs):
    Dc, Df, De = E.draws(0, 2000), E.draws(2000, 4000), E.draws(6000, 8000)
    M = {c: [] for c in cfgs}
    for s in names:                                             # CAL
        x, n = E.stream(Dc, tabs[s], centre=centre)
        st = E.stats20(x, n, cfgs)
        for c in cfgs:
            M[c].append(st[c][:, 15:45].max(1))
    thr = {c: float(np.quantile(np.concatenate(M[c]), 0.90, method="higher")) for c in cfgs}
    far = {c: [] for c in cfgs}; rmd = {c: [] for c in cfgs}; pd20 = {c: [] for c in cfgs}; pre = {c: [] for c in cfgs}
    for s in names:
        x, n = E.stream(Df, tabs[s], centre=centre)             # CONFIRM, no change
        st = E.stats20(x, n, cfgs)
        for c in cfgs:
            far[c].append(float((st[c][:, 15:45].max(1) >= thr[c]).mean()))
        x, n = E.stream(De, tabs[s], centre=centre)             # EVAL, -0.40R from session 26
        x = x.copy(); x[:, 25:] -= 0.40
        st = E.stats20(x, n, cfgs)
        for c in cfgs:
            early = first_alarm(st[c], thr[c], 16, 25) > 0
            f = first_alarm(st[c], thr[c], 26, 45)
            d = np.where(f > 0, f - 26 + 1, 20)[~early]
            rmd[c].append(float(np.minimum(d, 20).mean())); pd20[c].append(float((f[~early] > 0).mean())); pre[c].append(float(early.mean()))
    return thr, {c: np.array(v) for c, v in far.items()}, {c: np.array(v) for c, v in rmd.items()}, pd20, pre


def delta(a, b):
    """mean over series of (a - b), 95% interval by resampling series 2,000 times (default_rng(70901))"""
    d = a - b
    r = np.random.default_rng(70901).integers(0, len(d), size=(2000, len(d)))
    bs = d[r].mean(1)
    return dict(delta=float(d.mean()), lo=float(np.quantile(bs, .025)), hi=float(np.quantile(bs, .975)), n_second_faster=int((d > 0).sum()))


out = {"note": "Educational only - not financial advice. Live, LR8 after costs, DEV sessions 2026-10-06..12-01 (before ARENA) redrawn; "
               "42 surviving arena setups; 10% false-alarm rate per 30 active sessions; -0.40R step at session 26."}
thr, far, rmd, pd20, pre = run(True, CFG)
out["REG"] = {c: dict(threshold_s1=thr[c], threshold_frozen=frozen[("X1", c, 0.10)], far_confirm=float(far[c].mean()),
                      far_series_p90=float(np.quantile(far[c], .9)), rmd20_eval=float(rmd[c].mean()), pd20=float(np.mean(pd20[c])),
                      pre_tau_alarm_share=float(np.mean(pre[c]))) for c in CFG}
out["REG_delta_ROLL10_minus_PH"] = delta(rmd["B-ROLL10"], rmd["A-PH-d025"])
out["REG_delta_ROLLZ10_minus_PH"] = delta(rmd["B-ROLLZ10"], rmd["A-PH-d025"])
out["REG_delta_ROLLZ10_minus_CUS"] = delta(rmd["B-ROLLZ10"], rmd["A-CUS-S-k025"])
out["REG_delta_ROLLZ10_minus_BOC"] = delta(rmd["B-ROLLZ10"], rmd["B-BOC-l60-L10"])

thr2, far2, rmd2, pd202, pre2 = run(False, ["B-ROLL10", "B-ROLLZ10", "A-PH-d025"])
out["POSTHOC_own_level"] = {c: dict(threshold=thr2[c], far_confirm=float(far2[c].mean()), far_series_p10=float(np.quantile(far2[c], .1)),
                                    far_series_p50=float(np.quantile(far2[c], .5)), far_series_p90=float(np.quantile(far2[c], .9)),
                                    far_series_max=float(far2[c].max()), series_far_over_25pct=int((far2[c] > .25).sum()),
                                    series_far_zero=int((far2[c] == 0).sum()), rmd20_eval=float(rmd2[c].mean()), pd20=float(np.mean(pd202[c])))
                            for c in thr2}
out["POSTHOC_delta_ROLL10_minus_PH"] = delta(rmd2["B-ROLL10"], rmd2["A-PH-d025"])
# the registered (centred) B-ROLL10 threshold applied to own-level worlds: what the frozen rule does on real levels
Df = E.draws(2000, 4000)
f = []
for s in names:
    x, n = E.stream(Df, tabs[s], centre=False)
    f.append(float((E.stats20(x, n, ["B-ROLL10"])["B-ROLL10"][:, 15:45].max(1) >= thr["B-ROLL10"]).mean()))
f = np.array(f)
lvl = np.array([tabs[s][0][tabs[s][2]].mean() for s in names])
out["POSTHOC_frozen_ROLL10_on_own_level"] = dict(far_pooled=float(f.mean()), far_series_p10=float(np.quantile(f, .1)), far_series_p50=float(np.median(f)),
                                                 far_series_p90=float(np.quantile(f, .9)), series_far_over_25pct=int((f > .25).sum()),
                                                 corr_far_with_dev_mean=float(np.corrcoef(f, lvl)[0, 1]))
out["dev_mean_of_session_mean_R_42_series"] = dict(mean=float(lvl.mean()), p10=float(np.quantile(lvl, .1)), p50=float(np.median(lvl)),
                                                   p90=float(np.quantile(lvl, .9)), n_below_zero=int((lvl < 0).sum()), n_at_or_above_0p10=int((lvl >= 0.10).sum()))
(E.RES / "s1_blockS.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
