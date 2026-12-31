"""I9 slope / trend, T2 forward check (PREREG.md T2, last bullet): scored ONCE, no verdict weight, 2 planned configurations.
Sources: Live guesses (the real live p_v2 and the live outcome, origin/mcf-data-hunch) + 2-year backtest bars for the model inputs. Educational only - not financial advice.

usage:  t2_forward.py            after `t2.py fit` is complete (reads the December fold's saved PLUS and FULL; nothing is fitted here)
env:    PACK     data pack of build_slope.py (to the last complete session; the sessions after 12-24 are rows of its December fold)
        T2OUT    t2.py's scratch dir
        GUESSES  dir of guesses/<date>.csv exported from git, read-only:
                   git -C $MCF_ROOT fetch origin mcf-data-hunch && mkdir -p $D/hunch && git -C $MCF_ROOT archive FETCH_HEAD guesses | tar -x -C $D/hunch     (then GUESSES=$D/hunch/guesses)
        RES      results dir (default ../results; with DRY=1 it must be given and lie outside the repo)        MCF_ROOT  code checkout (default /home/user/MCF)
        DRY=1    code test on the sample pack: pack labels AND the live outcome are shuffled within day, made-up folds; no number is a result (t2.py)

What is scored: q = sigmoid(logit(live p_v2) + logit(PLUS) - logit(FULL)) against the live p_v2 itself, on the live outcome. PLUS and FULL are the DECEMBER fold's models
(fitted on the 240 sessions before 2026-12-01), so every scored session lies after the fit. Backfill rows are left out.
  (a) the sessions 2026-12-10..2026-12-24 (11 expected): Brier skill, CI from t with (sessions - 1) degrees of freedom (10 at 11 sessions), without the best day.
  (b) the complete sessions from 2026-12-28 on: per-session values and their sign ONLY, no interval. A session counts if its bars are complete (SPY traded in the session's
      last 3-min bar) and its guess file has a 15:51 bar. The list is written to RES/forward_sessions.txt BEFORE any forward row is scored; if that file already exists with
      another list the script stops (scored once).
Also printed: whether the live v2 model changed after 12-24 (the guess files' `model` tag and the last commit date of the frozen model file); if so, line (b) says so.
Writes RES/forward_sessions.txt, RES/t2_forward.csv. Configurations: 2 (line a, line b)."""
import os, subprocess, sys
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t2 as T, ielib as L
from mcf.data.bars import close_min
from mcf.hunch import v2 as V2
LO, CUT = "2026-12-10", "2026-12-24"
bs = lambda p, q, y: 100 * (1 - ((p - y) ** 2).sum() / ((q - y) ** 2).sum())

if __name__ == "__main__":
    PACK, OUT, RES = T.paths(); GS = Path(os.environ["GUESSES"]); pk = T.load(PACK); mon, tr, te = list(pk.folds())[-1]; assert mon == "2026-12" and (OUT / "DONE_fit").exists(); w = 121 * len(pk.sym); out = []
    ix = np.load(OUT / f"idx_{mon}.npy"); D = {v: np.load(OUT / f"{v}_{mon}.npy").astype(float) for v in ("PLUS", "FULL")}; assert (ix == te).all()
    def rows(g):
        """guess rows -> (kept guess rows, their position in the December fold's saved predictions, rows dropped)"""
        g = g[(g.b >= pk.m["g0"]) & (g.b <= pk.m["g0"] + 120)].reset_index(drop=True); r = T.rows_of(pk, g); pos = np.minimum(np.searchsorted(ix, r), len(ix) - 1)
        k = (ix[pos] == r) & np.isfinite(g.outcome.to_numpy(float)) & np.isfinite(D["PLUS"][pos]) & np.isfinite(D["FULL"][pos]); return g[k].reset_index(drop=True), pos[k], int((~k).sum())
    def line(g, pos):
        pv = g.p_v2.to_numpy(float); yy = g.outcome.to_numpy(float); q = L.sig(L.logit(pv) + L.logit(D["PLUS"][pos]) - L.logit(D["FULL"][pos])); return pv, yy, q
    # ---- the session list of line (b) first, from bars and guess files only (no outcome)
    js = pk.sym.index("SPY"); fl = np.load(pk.d / "raw_filled.npy", mmap_mode="r"); lst, why = [], []
    for i, d in enumerate(pk.dates):
        if d <= CUT: continue
        nb = (close_min(d) - 570) // 3; f = GS / f"{d}.csv"; bars_ok = bool(fl[i, nb - 1, js] == 0); g_ok = bool(f.exists() and (pd.read_csv(f, usecols=["bar_close"], dtype=str).bar_close == "15:51").any()); why.append(f"{d} bars_complete={bars_ok} guess_file_has_1551={g_ok}")
        if bars_ok and g_ok: lst.append(d)
    txt = "\n".join(lst) + "\n"; fs = RES / "forward_sessions.txt"; print("forward sessions after", CUT, ":", why)
    if fs.exists(): assert fs.read_text() == txt, "forward_sessions.txt exists with another list: the forward check is scored once (PREREG)"
    else: fs.write_text(txt)
    ga = T.guesses(GS, LO, CUT); ga = ga[ga.date.isin(set(pk.dates))]
    tags = {d: sorted(pd.read_csv(GS / f"{d}.csv", usecols=["model"], dtype=str).model.dropna().unique()) for d in sorted(set(ga.date)) + lst}; before = {t for d, v in tags.items() if d <= CUT for t in v}; after = {t for d, v in tags.items() if d > CUT for t in v}
    try: gd = subprocess.run(["git", "-C", str(V2.D.ROOT), "log", "-1", "--format=%cs", "--", str(V2.MODEL_PATH)], capture_output=True, text=True, timeout=60).stdout.strip()
    except Exception: gd = "unknown"
    refit = f"live v2 model tags to {CUT}: {sorted(before)}; after: {sorted(after)}; last commit of the frozen model file {V2.MODEL_PATH.name}: {gd or 'unknown'} -> " + ("NO sign of a refit after " + CUT if after <= before and (gd or "9") <= CUT else "CHECK: the live model may have been refitted after " + CUT + " (say so next to line b)"); print(refit)
    # ---- (a) 12-10..12-24
    if len(ga):
        g, pos, drop = rows(ga); pv, yy, q = line(g, pos); dd = ix[pos] // w; (a, _), (b, _) = L.bl(q, yy), L.bl(pv, yy); s = L.skill(a, b, dd); tq = float(stats.t.isf(.025, max(s["days"] - 1, 1)))
        out.append(dict(line="a", source="Live guesses (p_v2, outcome) + 2-year backtest bars (PLUS - FULL, December fold)", sessions=f"{g.date.min()}..{g.date.max()}", n_sessions=s["days"], n=s["n"], brier_skill=s["skill"], se=s["se"], lo_t=s["skill"] - tq * s["se"], hi_t=s["skill"] + tq * s["se"], df=s["days"] - 1, t=s["t"],
                        wo_best_day=s["wo_best_day"], best_day_share=s["best_day_share"], sign=int(np.sign(s["skill"])), corr_full_live=np.corrcoef(D["FULL"][pos], pv)[0, 1], hit_live=100 * ((pv > .5) == (yy > .5)).mean(), hit_plus=100 * ((q > .5) == (yy > .5)).mean(), majority=100 * max(yy.mean(), 1 - yy.mean()), dropped=drop))
    # ---- (b) complete sessions after 12-24: values and sign only
    if lst:
        gb = T.guesses(GS, lst[0], lst[-1]); g, pos, drop = rows(gb[gb.date.isin(lst)]); pv, yy, q = line(g, pos)
        for d in lst:
            u = (g.date == d).to_numpy(); v_ = bs(q[u], pv[u], yy[u]); out.append(dict(line="b", source="Live guesses (p_v2, outcome) + 2-year backtest bars (PLUS - FULL, December fold)", sessions=d, n_sessions=1, n=int(u.sum()), brier_skill=v_, sign=int(np.sign(v_)),
                                                                                  hit_live=100 * ((pv[u] > .5) == (yy[u] > .5)).mean(), hit_plus=100 * ((q[u] > .5) == (yy[u] > .5)).mean(), majority=100 * max(yy[u].mean(), 1 - yy[u].mean()), dropped=drop))
    O = pd.DataFrame(out); O["model_check"] = refit; O.to_csv(RES / "t2_forward.csv", index=False, float_format="%.6f"); b_ = O[O.line == "b"]
    if T.DRY: print("ran (DRY, labels and live outcomes shuffled within day - nothing is a result): line a", int((O.line == "a").sum()), "row over", int(O[O.line == "a"].n_sessions.sum()), "sessions; line b", len(b_), "sessions"); print(T.DRYNOTE)
    else:
        pd.set_option("display.width", 280, "display.max_columns", 40); print("Educational only - not financial advice. Forward check on Live guesses: scored once, no verdict weight."); print(O.drop(columns=["model_check", "source"]).round(5).to_string())
        print(f"line (b): {int((b_.sign > 0).sum())} of {len(b_)} sessions positive (values and sign only; no interval)")
    print("CONFIGS scored by this command: 2 (forward line a, forward line b). T2 running count: 5 fits + 6 no-refit scores + 2 = 13 (15 if the conditional safeguard ran).")
