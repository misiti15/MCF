"""T1 of I9 slope / trend (PREREG.md), part 2: the planned standing checks and controls around each reading. Source of every number: 2-year backtest bars.
usage: t1_added.py PACK_DIR RESULTS_DIR SCRATCH_DIR [workers=3]      after t1.py with the SAME three folders (needs SCRATCH/rows.npz, p_*_M1.npy, base_M1.npy and RESULTS/t1_main.csv)
       env DRY=1 = code test on the sample pack (labels shuffled within day, made-up folds; sl14lib.py). Never a result.
       env SKIP_REF_EXTRA=1 = the PREREG's cut no. 2 if the run is late: the reference rows' three extra tables are not run (they stay counted, as "dropped").
Scored here: 73 of T1's 94 planned configurations (all "planned", none [added]; the name follows I1's file):
  18  after the first minute   15 readings + 3 reference rows: the same Bin1 refitted on "next bar's close > the close of its own first minute" (tie = no) vs that label's base rate
  18  changed closes           15 + 3: Bin1 fitted and scored on the rows whose next close differs from this close, vs that label's own base rate (the tie control)
  19  over ret1                15 + 3 + the control lag1_lr6: joint table (20 ret1 bins x the reading's cells, k = 2000 toward the ret1 bin) vs the ret1-only table (last-bar control)
  15  over the ticker rate     15: p = logit(ticker rate) + logit(Bin1) - logit(base), vs the ticker rate (no new fit; t1.py's predictions)
   1  tie table                the unsigned u_lr6 on the label "next close unchanged", vs the tie base rate
   2  joint tables             s_a950 over 20 bins of fo; s_xs_lr6 over 20 bins of s_lr6
Holm over 15 (family fixed at 15) is printed inside each of the four 15-reading tables; reference rows and controls are outside Holm. Every row carries the day-clustered t and
95% CI (ielib.skill), the day-and-ticker t, the skill without the best day and without the top 2 days, and the skill on the sessions to 2026-12-24.
Writes RESULTS/t1_firstmin.csv, t1_changed.csv, t1_over_ret1.csv, t1_over_ticker.csv, t1_tie_table.csv, t1_joint.csv, t1_summary.csv (one line per reading: the numbers every
sentence about a T1 pass must carry) and t1_scoreboard.txt (the labels fixed in the PREREG, "ties only" / "(last bar only)" / "sorts names, not bars", and the scoreboard cell).
Last line: "configs 73". Educational only - not financial advice."""
import os, sys, time
os.environ.setdefault("OMP_NUM_THREADS", "1")
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent)); import ielib as L, sl14lib as S


def one(job):
    kind, v = job; t0 = time.time(); tag = dict(variant=v, table=kind, kind=KIND[v])
    if kind == "firstmin": p, p0, _ = S.bin1(F, T0, T1, pk.f(v, V), YS, v in CAT); r = S.paired_row(p, p0, YS[T0:T1], d, tk, pk.dates, **tag, label="next close > close of the next bar's first minute", vs="that label's training base rate")
    elif kind == "changed": p, p0, _ = S.bin1(F, T0, T1, pk.f(v, V), YC, v in CAT); r = S.paired_row(p, p0, YC[T0:T1], d, tk, pk.dates, **tag, label="M1 on changed closes only", vs="that label's training base rate")
    elif kind == "over_ret1": p, p0 = S.joint(F, T0, T1, Y, R1, pk.f(v, V), v in CAT); r = S.paired_row(p, p0, Y[T0:T1], d, tk, pk.dates, **tag, label="M1", vs="ret1 alone")
    elif kind == "over_ticker":
        pt = np.load(SCR / "p_ticker_M1.npy").astype(float); p = L.sig(L.logit(pt) + L.logit(np.load(SCR / f"p_{v}_M1.npy").astype(float)) - L.logit(np.load(SCR / "base_M1.npy").astype(float)))
        p0 = pt; r = S.paired_row(p, p0, Y[T0:T1], d, tk, pk.dates, **tag, label="M1", vs="the per-ticker rate")
    elif kind == "tie_table": p, p0, _ = S.bin1(F, T0, T1, pk.f(v, V), YU, v in CAT); r = S.paired_row(p, p0, YU[T0:T1], d, tk, pk.dates, **tag, label="next close unchanged", vs="the tie base rate")
    else: p, p0 = S.joint(F, T0, T1, Y, pk.f(JOINT[v], V), pk.f(v, V), v in CAT); r = S.paired_row(p, p0, Y[T0:T1], d, tk, pk.dates, **tag, label="M1", vs=JOINT[v] + " alone (20 bins)")
    np.save(SCR / f"p_{v}_{kind}.npy", p.astype(np.float32))
    print(f"{kind:11s} {v:15s} " + ("ran (DRY)" if S.DRY else f"skill {r['brier_skill']:+.4f}% [{r['lo']:+.4f},{r['hi']:+.4f}] t {r['t']:+.2f} 2way {r['t_day_ticker']:+.2f} wo1 {r['wo_best_day']:+.4f} wo2 {r['wo_top2_days']:+.4f}") + f" {time.time()-t0:.0f}s", flush=True)
    return r


if __name__ == "__main__":
    t00 = time.time(); pk = S.load(sys.argv[1]); RES, SCR = S.resdir(sys.argv[2]), Path(sys.argv[3]); NW = int(sys.argv[4]) if len(sys.argv) > 4 else 3; V = pk.valid
    Z = np.load(SCR / "rows.npz"); F = S.folds_pos(pk); T0, T1 = F[0][2].start, F[-1][2].stop; assert np.array_equal(Z["idx"], V[T0:T1]) and bool(Z["dry"]) == S.DRY, "SCRATCH is not this pack's t1.py run"
    d = Z["day"].astype(int); tk = pk.s(V[T0:T1]); R15, REF, CAT, CTL = pk.m["sl"], pk.m["sl_ref"], set(pk.m["sl_cat"]), pk.m["sl_ctl"]; KIND = {**{v: "reading" for v in R15}, **{v: "reference" for v in REF}, **{v: "control" for v in CTL}}
    Y = pk.y[V].astype(np.float64); sk = pk.skip[V]; YS = np.where(np.isfinite(sk), (sk > 0).astype(float), np.nan); nxt = pk.ret[1][V]; YC = np.where(nxt != 0, Y, np.nan); YU = (nxt == 0).astype(np.float64); R1 = pk.f("ret1", V)
    JOINT = {"s_a950": "fo", "s_xs_lr6": "s_lr6"}; REFX = [] if os.environ.get("SKIP_REF_EXTRA") else REF
    jobs = [("firstmin", v) for v in R15 + REFX] + [("changed", v) for v in R15 + REFX] + [("over_ret1", v) for v in R15 + REFX + CTL] + [("over_ticker", v) for v in R15] + [("tie_table", v) for v in pk.m["sl_unsigned"]] + [("joint", v) for v in JOINT]
    dropped = 9 - 3 * len(REFX); assert len(jobs) + dropped == 73
    with Pool(NW) as pool: R = pd.DataFrame(pool.map(one, jobs, chunksize=1))
    T = {}
    for kind, f in (("firstmin", "t1_firstmin.csv"), ("changed", "t1_changed.csv"), ("over_ret1", "t1_over_ret1.csv"), ("over_ticker", "t1_over_ticker.csv"), ("tie_table", "t1_tie_table.csv"), ("joint", "t1_joint.csv")):
        t = R[R.table == kind].reset_index(drop=True)
        if kind in ("firstmin", "changed", "over_ret1", "over_ticker"): t = S.add_holm(t, (t.kind == "reading").to_numpy(), bar=False)
        t.to_csv(RES / f, index=False, float_format="%.6g"); T[kind] = t
    M = pd.read_csv(RES / "t1_main.csv"); A = M[M.kind == "reading"].set_index("variant"); assert len(A) == 15; cols = ["brier_skill", "lo", "hi", "t", "t_day_ticker", "wo_best_day", "wo_top2_days", "p_holm", "pass_holm"]
    Sm = A[cols + ["best_day_share", "skill_to1224", "t_to1224", "pass_queue_bar", "pass_queue_bar_20x15"]].add_prefix("alone_")
    for kind in ("over_ret1", "firstmin", "changed", "over_ticker"): Sm = Sm.join(T[kind][T[kind].kind == "reading"].set_index("variant")[cols].add_prefix(kind + "_"))
    Sm.insert(0, "source", S.SRC); Sm["t_alone_lower_of_two"] = np.minimum(Sm.alone_t, Sm.alone_t_day_ticker); Sm["two_t_disagree_on_holm_step1"] = (Sm.alone_t.abs() >= 2.96) != (Sm.alone_t_day_ticker.abs() >= 2.96); Sm.reset_index().to_csv(RES / "t1_summary.csv", index=False, float_format="%.6g")
    n = {k: int(T[k].pass_holm.sum()) for k in ("over_ret1", "firstmin", "changed", "over_ticker")}; n_alone, n_q, n_q300 = int(A.pass_holm.sum()), int(A.pass_queue_bar.sum()), int(A.pass_queue_bar_20x15.sum())
    a = A.loc[A.brier_skill.idxmax()]; o = T["over_ret1"]; o = o[o.kind == "reading"]; b = o.loc[o.brier_skill.idxmax()]
    labels = [] if n_alone == 0 else [w for k, w in (("changed", '"ties only" (no reading passes Holm over 15 on changed closes)'), ("over_ret1", '"(last bar only)" (no reading passes Holm over 15 over ret1)'), ("over_ticker", '"sorts names, not bars" (no reading passes Holm over 15 over the ticker rate)')) if n[k] == 0]
    txt = (("DRY=1 CODE TEST: labels shuffled within day, every number below is meaningless and is not a result\n" if S.DRY else "") + "Educational only - not financial advice\n"
           f"I9 slope / trend, T1 scoreboard cell ({S.SRC} bars, sessions {pk.dates[d.min()]}..{pk.dates[d.max()]}, {len(np.unique(d))} test sessions):\n"
           f"best of 15 alone: {a.name} {a.brier_skill:+.4f}% [{a.lo:+.4f}, {a.hi:+.4f}] | best of 15 over ret1: {b.variant} {b.brier_skill:+.4f}% [{b.lo:+.4f}, {b.hi:+.4f}]\n"
           f"pass Holm over 15: alone {n_alone}; over ret1 {n['over_ret1']}; after the first minute {n['firstmin']}; changed closes {n['changed']}; over the ticker rate {n['over_ticker']}\n"
           f"pass the queue bar (t >= 3.73): {n_q}; pass the 20 x 15 queue bar (t >= {A.queue_bar_20x15_t.iloc[0]:.2f}): {n_q300}\n"
           f"T1 class before T2: {'WEAK or better (at least one reading passes Holm over 15 alone)' if n_alone else 'no reading passes Holm over 15 alone'}\n"
           f"labels fixed in the PREREG that apply: {'; '.join(labels) if labels else 'none'}\n"
           f"configurations: t1.py 21 + t1_added.py {len(R)} scored" + (f" + {dropped} dropped (reference rows' extra tables, PREREG cut no. 2), still counted" if dropped else "") + " = 94 planned for T1\n")
    (RES / "t1_scoreboard.txt").write_text(txt)
    if S.DRY: print("ran (DRY):", len(R), "configs;", {k: len(t) for k, t in T.items()}, "| t1_summary.csv", Sm.shape, "| t1_scoreboard.txt written;", S.DRYMSG)
    else:
        pd.set_option("display.width", 260)
        for k, t in T.items(): print("==", k); print(t.drop(columns=["source", "label", "table"]).round(5).to_string())
        print(Sm.round(5).T.to_string()); print(txt)
    print("configs", len(R) + dropped, f"(T1 part 2 of 94: {len(R)} scored" + (f", {dropped} dropped but counted" if dropped else "") + f"; {S.SRC} bars) done", round(time.time() - t00), "s")
