"""I5 T1, planned (PREREG.md): does each reading add to the last bar's own move (ret1)? Joint table (20 ret1 bins x the reading's Bin1 cells, shrunk k=2000 to the ret1 bin)
against the ret1-only table (I1's t1_added.py method, I3's t1_ret1.py). 15 readings (Holm over 15) + 6 reference rows (outside Holm) = 21 planned configurations.
usage: t1_ret1.py PACK RESULTS SCRATCH [workers=3]      after t1.py (needs SCRATCH/rows.npz and RESULTS/t1_main.csv); env DRY=1 = code test on a sample pack
Writes RESULTS/t1_over_ret1.csv and RESULTS/t1_scoreboard.txt: the label fixed in the PREREG ("WEAK (last bar only)" if no reading passes Holm over 15 in this table)
and the scoreboard cell (best of 15 alone and best of 15 over ret1, side by side). 2-year backtest bars. Educational only - not financial advice."""
import sys; from pathlib import Path; from multiprocessing import Pool; import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent)); import ielib as L, rslib as RL
pk = RL.load(sys.argv[1]); RES, SCR = Path(sys.argv[2]), Path(sys.argv[3]); V = pk.valid; y = pk.y[V].astype(float); r = pk.f("ret1", V); Z = np.load(SCR / "rows.npz"); T0 = np.searchsorted(V, Z["idx"][0]); T1 = T0 + len(Z["idx"]); d = Z["day"].astype(int)
FO = RL.folds_pos(pk); assert FO[0][2].start == T0 and FO[-1][2].stop == T1; R15, REF, CAT = pk.m["rs"], pk.m["rs_ref"], set(pk.m["rs_cat"]); tk = pk.s(V[T0:T1])
def one(v):
    p, p0 = RL.joint(FO, T0, T1, y, r, pk.f(v, V), v in CAT); np.save(SCR / f"p_{v}_over_ret1.npy", p.astype(np.float32)); return RL.paired_row(p, p0, y[T0:T1], d, tk, variant=v, kind="reading" if v in R15 else "reference", vs="ret1 alone")
if __name__ == "__main__":
    with Pool(int(sys.argv[4]) if len(sys.argv) > 4 else 3) as P: R = pd.DataFrame(P.map(one, R15 + REF, chunksize=1))
    k = R.kind == "reading"; assert k.sum() == 15; R.loc[k, "p_holm"] = RL.holm(R.loc[k, "p2"].to_numpy(), 15); R["pass_holm"] = (R.p_holm < .05) & (R.skill > 0); R.to_csv(RES / "t1_over_ret1.csv", index=False, float_format="%.6g")
    M = pd.read_csv(RES / "t1_main.csv"); A = M[(M.kind == "reading") & (M.label == "M1")]; a = A.loc[A.brier_skill.idxmax()]; b = R[k].loc[R[k].skill.idxmax()]; n_alone, n_ret1 = int(A.pass_holm.sum()), int(R[k].pass_holm.sum())
    lab = "no reading passes Holm over 15 alone" if n_alone == 0 else ("a WEAK is written 'WEAK (last bar only)': no reading passes Holm over 15 in the over-ret1 table" if n_ret1 == 0 else f"{n_ret1} of 15 pass Holm over 15 in the over-ret1 table")
    txt = (f"Educational only - not financial advice\nI5 T1 scoreboard cell (2-year backtest bars): best of 15 alone: {a.variant} {a.brier_skill:+.4f}% [{a.lo:+.4f}, {a.hi:+.4f}] | best of 15 over ret1: {b.variant} {b.skill:+.4f}% [{b.lo:+.4f}, {b.hi:+.4f}]\n"
           f"pass Holm over 15 alone: {n_alone}; over ret1: {n_ret1}; pass the queue bar (t >= 3.73): {int(A.pass_queue_bar.sum())}; pass the 20 x 15 queue bar: {int(A.pass_queue_bar_20x15.sum())}\nlabel: {lab}\n")
    (RES / "t1_scoreboard.txt").write_text(txt)
    if RL.DRY: print("ran (DRY):", len(R), "configs")
    else: pd.set_option("display.width", 250); print(R.round(5).to_string()); print(txt)
