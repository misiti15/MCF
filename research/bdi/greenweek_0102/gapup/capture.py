"""GW9 gapup - step 4: capture rate on SPY gap-up sessions, candidates (GUF1, GUP1; E2 2-year screen trades) vs the live book.
A candidate catches a catalogue move when it has a trade on the symbol, on the move's side, entered between decision - 30 min and
the extreme (research/bdi/moves/moves.py rule). R captured = the candidate's after-cost screen R on those trades (t1s1).
Usage: python capture.py <scratch> -> capture_out.txt. Educational only - not financial advice."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
S = Path(sys.argv[1]); HERE = Path(__file__).resolve().parent
T = pd.read_csv(HERE / "trades_gapup.csv.gz"); T = T[T.grp == "RULE"]
mn = lambda tod: (tod // 100) * 60 + tod % 100
T["m"] = mn(T.tod)
out = []
def p(*a): out.append(" ".join(str(x) for x in a)); print(out[-1], flush=True)
def cap(C, label, cands=("GUF1", "GUP1")):
    # C: date, symbol, side, m0 (decision minute), m1 (extreme minute)
    rows = []
    for name, X in [(c, T[T.cand == c]) for c in cands] + [("GUF1+GUP1", T)]:
        J = C.merge(X[["date", "symbol", "side", "m", "r"]], on=["date", "symbol", "side"], how="left")
        J["hit"] = J.m.between(J.m0 - 30, J.m1)
        W = C.merge(X[["date", "symbol", "side", "m", "r"]].rename(columns={"side": "tside"}), on=["date", "symbol"], how="left")
        wrong = W[(W.tside.notna()) & (W.tside != W.side) & W.m.between(W.m0 - 30, W.m1)]
        h = J[J.hit]
        rows.append(dict(set=label, book=name, sessions=C.date.nunique(), moves=len(C), caught=len(h), capture=round(len(h) / max(1, len(C)), 4),
                         R_captured=round(h.r.sum(), 2), avg_R_on_catch=round(h.r.mean(), 3) if len(h) else None,
                         wrong_side=len(wrong), R_wrong=round(wrong.r.sum(), 2),
                         trades_on_those_sessions=int(X.date.isin(C.date.unique()).sum()), R_all_trades=round(X[X.date.isin(C.date.unique())].r.sum(), 1)))
    return pd.DataFrame(rows)
# ------------------------------------------------------------ 2-year catalogue (all names; no blackout calendar)
sd = pd.read_csv(S / "spy_days.csv").set_index("date")
C = pd.read_parquet(S / "cat2y.parquet"); C = C[C.date.map(sd.spy_gap) >= 0.30]
C["m0"] = mn(C.tod); C["m1"] = C.m0 + C.move_min
C["split"] = np.where(C.date <= "2025-12-31", "TRAIN", np.where(C.date <= "2026-10-05", "VALID", "LATE"))
p("== 2-year history bars catalogue, SPY gap-up sessions (top 25 per side, decision 09:50..14:30; all names, no blackout cut available)")
for sp in ("TRAIN", "VALID", "LATE"):
    p(cap(C[C.split == sp][["date", "symbol", "side", "m0", "m1"]], f"2y {sp}").to_string(index=False))
# ------------------------------------------------------------ Live catalogue, gap-up sessions covered by the frames (<= 2026-12-03)
M = pd.read_csv(S / "moves.csv"); b = pd.read_csv(S / "spy_live_daily.csv", index_col=0)
M = M[(M.date.map(b.gap) >= 0.30) & (M.date <= "2026-12-03") & M.set.isin(["all", "tradable"])]
hm = lambda s: s.str[:2].astype(int) * 60 + s.str[3:].astype(int)
M["m0"] = hm(M.decision); M["m1"] = hm(M.extreme)
p("\n== Live catalogue (moves.csv), SPY gap-up sessions 2026-11-02..12-01 (9 sessions; candidates = E2 screen trades on the same sessions, LATE split)")
for sset in ("all", "tradable"):
    X = M[M.set == sset]
    p(cap(X[["date", "symbol", "side", "m0", "m1"]], f"Live {sset}").to_string(index=False))
    p(f"   live book (Live, journals): caught {int((X.n_right > 0).sum())}/{len(X)} = {(X.n_right > 0).mean():.3f}, R captured {X.r_captured.sum():+.2f}, wrong-side lots {int(X.n_wrong.sum())} ({X.r_wrong.sum():+.2f}R)")
    Y = X[X.decision >= "09:50"]
    p(cap(Y[["date", "symbol", "side", "m0", "m1"]], f"Live {sset}, decided >= 09:50").to_string(index=False))
    p(f"   live book (Live): caught {int((Y.n_right > 0).sum())}/{len(Y)} = {(Y.n_right > 0).mean():.3f}, R captured {Y.r_captured.sum():+.2f}")
p("Educational only - not financial advice.")
(HERE / "capture_out.txt").write_text("\n".join(out) + "\n")
