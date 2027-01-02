"""I16 T2 forward check (I14's t2_forward.py unchanged in method) (PREREG.md T2, last bullet): scored ONCE, no verdict weight, 1 planned configuration. Live guesses (the real p_v2) + 2-year backtest bars for the inputs.
usage: t2_forward.py        after stage "primary" of `t2.py fit` is complete for the December fold
env:   PACK, T2OUT (t2.py's scratch: PLUS / FULL of the December fold), GUESSES (dir of origin/mcf-data-hunch guesses/2026-12-*.csv), RES (default ../results)
What is scored: q = sigmoid(logit(live p_v2) + logit(PLUS) - logit(FULL)) against the live p_v2 itself, on the live outcome; PLUS and FULL are the DECEMBER fold's
models (fitted on the 240 sessions before 2026-12-01). Sessions 2026-12-10..12-31, all that exist, backfill rows out. Brier skill, day-clustered; the CI uses t with
(sessions - 1) degrees of freedom. The standard error is printed before the skill. Also: per session values, the hit rate on all rows and on the top 40 per bar
(live: the `top40_v2` flag; adjusted: the 40 most confident q of the same bar).
These sessions were scored by earlier Explorer runs for other indicators: it can agree or contradict, not prove.
Writes RES/t2_forward.csv (line "all" + one line per session). Educational only - not financial advice."""
import os, sys
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats
sys.path.insert(0, str(Path(__file__).parent))
import ielib as L
from t2_score import top40
PACK, OUT, GS = (Path(os.environ[k]) for k in ("PACK", "T2OUT", "GUESSES")); RES = Path(os.environ.get("RES", Path(__file__).parents[1] / "results")); LO, HI = "2026-12-10", "2026-12-31"

if __name__ == "__main__":
    pk = L.Pack(PACK); mon = "2026-12"; w = 121 * len(pk.sym)
    d = pd.concat([pd.read_csv(f, dtype={"date": str}) for f in sorted(GS.glob("2026-12-*.csv")) if LO <= f.stem <= HI]); n_files = d.date.nunique(); n_bf = int((d.backfill != 0).sum()); d = d[(d.backfill == 0) & d.p_v2.notna()].reset_index(drop=True); assert d.date.isin(set(pk.dates)).all()
    di = {x: i for i, x in enumerate(pk.dates)}; si = {x: i for i, x in enumerate(pk.sym)}; ra = ((d.date.map(di) * 121 + d.b - pk.m["g0"]) * len(pk.sym) + d.symbol.map(si)).to_numpy(np.int64)
    ix = np.load(OUT / f"idx_{mon}.npy"); D = {v: np.load(OUT / f"{v}_{mon}.npy").astype(float) for v in ("PLUS", "FULL")}
    pos = np.minimum(np.searchsorted(ix, ra), len(ix) - 1); k = (ix[pos] == ra) & np.isfinite(d.outcome.to_numpy(float)); pos = pos[k]; g = d[k].reset_index(drop=True); pv = g.p_v2.to_numpy(float); yy = g.outcome.to_numpy(float); dd = ra[k] // w
    lm = float((pk.y[ix[pos]] == yy).mean()); q = L.sig(L.logit(pv) + L.logit(D["PLUS"][pos]) - L.logit(D["FULL"][pos])); (a, al), (b, bl_) = L.bl(q, yy), L.bl(pv, yy); s = L.skill(a, b, dd); sl = L.skill(al, bl_, dd); tq = float(stats.t.isf(.025, max(s["days"] - 1, 1)))
    print(f"forward check: {s['days']} sessions {g.date.min()}..{g.date.max()} ({n_files} guess files, {n_bf} backfill rows out, {int((~k).sum())} live rows dropped: not in the pack's test rows or no outcome), {s['n']} rows; live outcome = pack label on {100 * lm:.3f}% of rows")
    print(f"STANDARD ERROR FIRST: {s['se']:.4f} points of Brier skill (day-clustered, {s['days']} sessions) -> only an effect beyond about +-{tq * s['se']:.4f} could be told from 0")
    t40 = g.top40_v2.to_numpy(float) == 1; bar = ra[k] // len(pk.sym); q40 = top40(q, bar); hl, hq = ((pv > .5) == (yy > .5)), ((q > .5) == (yy > .5))
    row = lambda name, u, ss, sll: dict(line=name, n_sessions=ss["days"], n=int(u.sum()), brier_skill=ss["skill"], se=ss["se"], lo_t=ss["skill"] - tq * ss["se"] if name == "all" else np.nan, hi_t=ss["skill"] + tq * ss["se"] if name == "all" else np.nan, df=ss["days"] - 1, t=ss["t"], wo_best_day=ss["wo_best_day"] if name == "all" else np.nan, best_day_share=ss["best_day_share"] if name == "all" else np.nan, logloss_skill=sll["skill"],
                                       hit_live=100 * hl[u].mean(), hit_adjusted=100 * hq[u].mean(), majority=100 * max(yy[u].mean(), 1 - yy[u].mean()), top40_hit_live=100 * hl[u & t40].mean(), top40_hit_adjusted=100 * hq[u & q40].mean(), top40_n_live=int((u & t40).sum()), top40_n_adjusted=int((u & q40).sum()), corr_full_live=np.corrcoef(D["FULL"][pos][u], pv[u])[0, 1], sign_changed_pct=100 * ((q > .5) != (pv > .5))[u].mean())
    out = [row("all", np.ones(len(g), bool), s, sl)]
    for x in sorted(g.date.unique()):
        u = (g.date == x).to_numpy(); out.append(row(x, u, L.skill(a[u], b[u], dd[u]), L.skill(al[u], bl_[u], dd[u])))
    O = pd.DataFrame(out); O.to_csv(RES / "t2_forward.csv", index=False, float_format="%.6f"); pd.set_option("display.width", 260, "display.max_columns", 40); print(O.round(4).to_string()); print("sessions positive:", int((O.brier_skill[1:] > 0).sum()), "of", len(O) - 1)
