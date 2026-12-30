"""I5 T2 forward check (PREREG.md T2, last bullet): scored ONCE, no verdict weight, 2 planned configurations. Live guesses (the real p_v2) + 2-year backtest bars for the inputs.
usage: t2_forward.py        after `t2.py fit` is complete
env:   PACK   main pack (build_rs.py, END=2026-12-24)            FPACK  forward pack (build_rs.py with ONLY_LAST=1 and END=<last complete session>: the sessions after 12-24)
       T2OUT  t2.py's scratch dir (PLUS / FULL of the December fold)      GUESSES  dir of origin/mcf-data-hunch guesses/2026-12-*.csv (and later months if FPACK reaches them)
       RES    results dir (default ../results)      CUT (default 2026-12-24; only a DRY code test may move it)      DRY=1 code test on a sample pack (rslib.py)
What is scored: q = sigmoid(logit(live p_v2) + logit(PLUS) - logit(FULL)) against the live p_v2, on the live outcome, PLUS and FULL being the DECEMBER fold's models
(fitted on the 240 sessions before 2026-12-01).
  (a) sessions 2026-12-10..CUT (fifth use of these guesses): Brier skill, CI from t with (sessions - 1) degrees of freedom (10 at 11 sessions). From t2.py's saved predictions.
  (b) sessions after CUT (first Explorer use): per-session values and their sign ONLY, no interval. The December fold's FULL and PLUS are refitted here exactly as t2.py fits
      them (same rows, seed, settings; the refit is checked against t2.py's saved December predictions) and applied to the forward pack's rows.
      A session counts if its bars are complete (SPY traded in the session's last 3-min bar) and its guess file has a 15:51 bar. The list is written to
      RES/forward_sessions.txt BEFORE any forward row is scored; if that file already exists with another list the script stops (scored once).
Also printed: whether the live v2 model changed after CUT (the guess files' `model` tag and the last commit date of the frozen model file).
Writes RES/forward_sessions.txt, RES/t2_forward.csv. Educational only - not financial advice."""
import json, os, subprocess, sys
os.environ.setdefault("OMP_NUM_THREADS", "4")
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats
sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, os.environ.get("MCF_ROOT", "/home/user/MCF"))
import ielib as L, rslib as RL, t2 as T
from mcf.data.bars import close_min
from mcf.hunch import v2 as V2
PACK, FPACK, OUT, GS = (Path(os.environ[k]) for k in ("PACK", "FPACK", "T2OUT", "GUESSES")); RES = Path(os.environ.get("RES", Path(__file__).parents[1] / "results")); CUT = os.environ.get("CUT", "2026-12-24"); assert RL.DRY or CUT == "2026-12-24"
bs = lambda p, q, y: 100 * (1 - ((p - y) ** 2).sum() / ((q - y) ** 2).sum())

def guesses(lo, hi=None):
    d = pd.concat([pd.read_csv(f, dtype={"date": str, "bar_close": str}) for f in sorted(GS.glob("20*.csv")) if f.stem >= lo and (hi is None or f.stem <= hi)]); return d[(d.backfill == 0) & d.p_v2.notna()].reset_index(drop=True)

def rows_of(pk, d):
    di = {x: i for i, x in enumerate(pk.dates)}; si = {x: i for i, x in enumerate(pk.sym)}; return ((d.date.map(di) * 121 + d.b - pk.m["g0"]) * len(pk.sym) + d.symbol.map(si)).to_numpy(np.int64)

if __name__ == "__main__":
    pk = RL.load(PACK); mon, tr, te = list(pk.folds())[-1]; assert mon == "2026-12"; out = []; w = 121 * len(pk.sym)
    # ---- (a) 12-10..CUT from the saved December predictions
    ga = guesses("2026-12-10", CUT); ga = ga[ga.date.isin(set(pk.dates))]; ra = rows_of(pk, ga); ix = np.load(OUT / f"idx_{mon}.npy"); D = {v: np.load(OUT / f"{v}_{mon}.npy").astype(float) for v in ("PLUS", "FULL")}
    pos = np.minimum(np.searchsorted(ix, ra), len(ix) - 1); k = (ix[pos] == ra) & np.isfinite(ga.outcome.to_numpy(float)); pos = pos[k]; g = ga[k]; pv = g.p_v2.to_numpy(float); yy = g.outcome.to_numpy(float); dd = ra[k] // w
    q = L.sig(L.logit(pv) + L.logit(D["PLUS"][pos]) - L.logit(D["FULL"][pos])); (a, _), (b, _) = L.bl(q, yy), L.bl(pv, yy); s = L.skill(a, b, dd); tq = float(stats.t.isf(.025, max(s["days"] - 1, 1)))
    out.append(dict(line="a", sessions=f"{g.date.min()}..{g.date.max()}", n_sessions=s["days"], n=s["n"], brier_skill=s["skill"], se=s["se"], lo_t=s["skill"] - tq * s["se"], hi_t=s["skill"] + tq * s["se"], df=s["days"] - 1, t=s["t"], wo_best_day=s["wo_best_day"], sign=int(np.sign(s["skill"])),
                    corr_full_live=np.corrcoef(D["FULL"][pos], pv)[0, 1], hit_live=100 * ((pv > .5) == (yy > .5)).mean(), hit_plus=100 * ((q > .5) == (yy > .5)).mean(), majority=100 * max(yy.mean(), 1 - yy.mean()), dropped=int((~k).sum())))
    # ---- (b) sessions after CUT: the list first, from bars and guess files only
    fp = L.Pack(FPACK); assert fp.sym == pk.sym and fp.m["rs_new"] == pk.m["rs_new"]; js = fp.sym.index("SPY"); fl = np.load(fp.d / "raw_filled.npy", mmap_mode="r"); lst, why = [], []
    for i, d in enumerate(fp.dates):
        if d <= CUT: continue
        nb = (close_min(d) - 570) // 3; f = GS / f"{d}.csv"; bars_ok = bool(fl[i, nb - 1, js] == 0); g_ok = f.exists() and (pd.read_csv(f, usecols=["bar_close"], dtype=str).bar_close == "15:51").any(); why.append(f"{d} bars_complete={bars_ok} guess_file_has_1551={bool(g_ok)}")
        if bars_ok and g_ok: lst.append(d)
    txt = "\n".join(lst) + "\n"; fs = RES / "forward_sessions.txt"; print("forward sessions after", CUT, ":", why)
    if fs.exists(): assert fs.read_text() == txt, "forward_sessions.txt exists with another list: the forward check is scored once (PREREG)"
    else: fs.write_text(txt)
    tags = {d: sorted(pd.read_csv(GS / f"{d}.csv", usecols=["model"], dtype=str).model.dropna().unique()) for d in sorted(set(ga.date)) + lst}; before = {t for d, v in tags.items() if d <= CUT for t in v}; after = {t for d, v in tags.items() if d > CUT for t in v}
    try: gd = subprocess.run(["git", "-C", str(V2.D.ROOT), "log", "-1", "--format=%cs", "--", str(V2.MODEL_PATH)], capture_output=True, text=True, timeout=60).stdout.strip()
    except Exception: gd = "unknown"
    refit = f"live v2 model tags to {CUT}: {sorted(before)}; after: {sorted(after)}; last commit of the frozen model file {V2.MODEL_PATH.name}: {gd or 'unknown'} -> " + ("NO sign of a refit after " + CUT if after <= before and (gd or "9") <= CUT else "CHECK: the live model may have been refitted after " + CUT + " (say so next to line b)"); print(refit)
    if lst:
        Vv, allc, VW = T.design(pk); jx = {c: j for j, c in enumerate(allc)}; s_ = T.sample(tr, pk.y); X, y = pk.X(allc, s_), pk.y[s_]; Tt, gg = pk.tod(s_), pk.s(s_); teo = te[np.isfinite(pk.y[te])]; Xm = pk.X(allc, teo)
        gb = guesses(lst[0], lst[-1]); gb = gb[gb.date.isin(lst)].reset_index(drop=True); rb = rows_of(fp, gb); kb = np.isfinite(fp.c0.reshape(-1)[rb]) & np.isfinite(gb.outcome.to_numpy(float)); gb, rb = gb[kb], rb[kb]; Xf = fp.X(allc, rb); F = {}
        for v in ("FULL", "PLUS"):
            a_, c_, tree = Vv[v]; pr = T.fitver(X, y, Tt, gg, [jx[k_] for k_ in a_], [jx[k_] for k_ in c_], tree); chk = float(np.abs(pr(Xm, pk.tod(teo), pk.s(teo))[0] - np.load(OUT / f"{v}_{mon}.npy")[np.isfinite(pk.y[te])]).max())
            print(f"refit of {v} (December fold) against t2.py's saved predictions: max abs difference {chk:.2e}", "OK" if chk < 1e-4 else "WARNING: not the same model, say so next to line b"); F[v] = pr(Xf, fp.tod(rb), fp.s(rb))[0].astype(float); out_chk = chk
        pv = gb.p_v2.to_numpy(float); yy = gb.outcome.to_numpy(float); q = L.sig(L.logit(pv) + L.logit(F["PLUS"]) - L.logit(F["FULL"]))
        for d in lst:
            u = (gb.date == d).to_numpy(); v_ = bs(q[u], pv[u], yy[u]); out.append(dict(line="b", sessions=d, n_sessions=1, n=int(u.sum()), brier_skill=v_, sign=int(np.sign(v_)), hit_live=100 * ((pv[u] > .5) == (yy[u] > .5)).mean(), hit_plus=100 * ((q[u] > .5) == (yy[u] > .5)).mean(), majority=100 * max(yy[u].mean(), 1 - yy[u].mean()), dropped=int((~kb).sum())))
    O = pd.DataFrame(out); O["model_check"] = refit; O.to_csv(RES / "t2_forward.csv", index=False, float_format="%.6f")
    if RL.DRY: print("ran (DRY): line a", int((O.line == "a").sum()), "row, line b", int((O.line == "b").sum()), "sessions")
    else:
        pd.set_option("display.width", 250); print(O.drop(columns=["model_check"]).round(5).to_string()); b_ = O[O.line == "b"]
        print(f"line (b): {int((b_.sign > 0).sum())} of {len(b_)} sessions positive (values and sign only; no interval)")
