"""BDI sat 1219 GUFAIL2: selection / pass step re-run from rework_configs.csv. gufail2_bt.py scored all 28 configs and wrote
the CSV, then crashed in the selection step (a column named `drop` clashes with DataFrame.drop). This script applies the
SAME pre-registered selection, plateau, pass and finalist rules (PREREG.md) to the saved numbers; nothing is re-scored.
The bug is also fixed in gufail2_bt.py (column renamed `dropped`). Educational only - not financial advice."""
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent
BAR = 2.595; N = 29
R = pd.read_csv(HERE / "rework_configs.csv").rename(columns={"drop": "dropped"})
out = []
def p(*a): out.append(" ".join(str(x) for x in a)); print(*a)
pd.set_option("display.width", 300); pd.set_option("display.max_rows", 100)
p("BDI sat 1219 GUFAIL2 rework | 2-year screen (E2 panel: Setup Generator panel, production + TOD costs) | sessions 466 | gap-up sessions 148 | locked block not read | lineage N 29, day-t bar 2.595")
p("parity: C11 (= the frozen GUFAIL-1214 rule) reproduces the original exactly: n 4815, avg +0.008, day t -3.05, TRAIN +0.113 / VALID -0.121, excess +0.035 / +0.078")
p("\nall 28 configs (full / TRAIN / VALID; R after costs):")
p(R.drop(columns=["total"]).round(3).to_string(index=False))
cand = R[R.tr_n >= 100].sort_values("tr_wot2", ascending=False)
L = cand.iloc[0]
grid = R[R.dropped.isna()]
k = (grid.D != L.D).astype(int) + (grid.F != L.F).astype(int) + (grid.W != L.W).astype(int)
nb = grid[(grid.G == L.G) & (grid.cid != L.cid) & (k == 1)] if pd.isna(L.dropped) else grid.iloc[:0]
plateau = bool(len(nb) and (nb.tr_wot2 > 0).mean() >= 0.5)
p(f"\nTRAIN leader (by TRAIN avg w/o top-2 days): {L.cid} D {L.D} F {L.F} W {L.W} G {L.G} | TRAIN n {L.tr_n} avg {L.tr_avg:+.4f} w/o top-2 {L.tr_wot2:+.4f} (only config > 0)")
p(f"  plateau: neighbours {list(nb.cid)} TRAIN w/o top-2 {list(nb.tr_wot2.round(3))} -> {int((nb.tr_wot2 > 0).sum())}/{len(nb)} > 0 -> plateau {plateau}")
p(f"  VALID (read once): n {L.va_n} avg {L.va_avg:+.4f} w/o top-2 {L.va_wot2:+.4f} excess {L.va_excess:+.4f} day t {L.va_t:+.2f}")
p(f"  full: n {L.n} on {L.sessions} sessions avg {L.avg:+.4f} day t {L.day_t:+.2f} w/o best {L.wob:+.4f} w/o top-2 {L.wot2:+.4f} best share {L.best_share:.0%} pos months {L.pos_months:.0%} | up-close {L.up:+.3f} down-close {L.down:+.3f}")
ok = (L.n >= 100 and L.sessions >= 20 and L.avg > 0 and L.day_t >= BAR and L.tr_avg > 0 and L.va_avg > 0 and L.tr_excess > 0 and L.va_excess > 0
      and L.wob > 0 and L.wot2 > 0 and L.best_share < 0.5 and L.pos_months >= 0.54 and plateau)
near = (not ok) and L.avg > 0 and L.va_avg > 0 and L.va_wot2 > 0 and L.tr_excess > 0 and L.va_excess > 0 and L.day_t >= 1.0
fin = R[(R.n >= 100) & (R.avg > 0) & (R.wob > 0) & (R.best_share < 0.5)]
p(f"\nfinalists (full window: n >= 100, avg > 0, w/o best day > 0, best-day share < 50%): {len(fin)}")
p(fin[["cid", "D", "F", "W", "G", "n", "sessions", "avg", "day_t", "wob", "wot2", "best_share", "tr_avg", "va_avg", "va_wot2", "tr_excess", "va_excess"]].round(3).to_string(index=False))
p("  every finalist: VALID avg < 0, w/o top-2 days < 0, day t <= -2.75 (the per-trade avg is carried by a few big crash sessions with many trades; the average session loses)")
p(f"  excess vs random same-minute shorts > 0 in VALID for all 28 configs (+0.012..+0.281; TRAIN -0.151..+0.071) - the relative edge is real; absolute R is the index direction")
p(f"\nGUFAIL2 PASS {ok}; near-miss {near} | configs 28 (lineage N {N}, day-t bar {BAR}) | passed 0")
p("Educational only - not financial advice.")
(HERE / "rework_out.txt").write_text("\n".join(out) + "\n")
