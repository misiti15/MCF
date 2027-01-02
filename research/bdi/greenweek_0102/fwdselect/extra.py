"""GW5 fwdselect step 4 (ADDED AFTER SCORING, labelled so in NOTES): post-ARENA folds only + robust columns of the
top-10 books. cd /home/user/MCF && python <this> <out dir>
Educational only - not financial advice."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, ".")
from mcf.analytics import robust  # noqa: E402

O = Path(sys.argv[1])
F = pd.read_csv(O / "folds.csv")
B = pd.read_csv(O / "book_daily.csv")
out = []
for view in ("V1", "V2"):
    out.append(f"\n## {view}: post-ARENA WEEK folds (cuts 12-04..12-24, test weeks 12-07..12-31)")
    W = F[(F.view == view) & (F.kind == "week") & (F.cut >= "2026-12-04")]
    ref = W[W.rule == "REF_all"]
    out.append(f"all-eligible: {ref.R.sum():+.1f}R / {int(ref.lots.sum())} = {ref.R.sum()/ref.lots.sum():+.3f}/lot")
    for top in (10, 20):
        for rule, x in W[W.top == top].groupby("rule"):
            out.append(f"top{top} {rule:22s} {x.R.sum():+7.1f}R / {int(x.lots.sum()):4d} = {x.R.sum()/x.lots.sum():+.3f}/lot  rho {x.rho.mean():+.3f}")
    Dd = B[(B.view == view) & (B.kind == "day") & (B.date >= "2026-12-07")]
    out.append(f"post-ARENA DAY folds ({Dd.date.nunique()} next-days): book R top10 / top20, all-eligible "
               f"{Dd[Dd.rule=='REF_all'].R.sum():+.1f}R")
    for rule in sorted(Dd.rule.unique()):
        if rule == "REF_all":
            continue
        a = Dd[(Dd.rule == rule) & (Dd.top == 10)]
        b = Dd[(Dd.rule == rule) & (Dd.top == 20)]
        out.append(f"  {rule:22s} {a.R.sum():+7.1f} ({a.lots.sum()} lots, green {int((a.R>0).sum())}/{len(a)}) | {b.R.sum():+7.1f} ({b.lots.sum()} lots)")
    out.append(f"\n## {view}: robust columns, top-10 DAY-fold book (picked the night before, next session), all folds")
    for rule in ("R0_C20", "R3_dayT", "R6_combo_woT2_dayT"):
        a = B[(B.view == view) & (B.kind == "day") & (B.top == 10) & (B.rule == rule)]
        days = {d: [int(l), float(r)] for d, l, r in zip(a.date, a.lots, a.R) if l}
        tot, n = sum(v[1] for v in days.values()), sum(v[0] for v in days.values())
        best = max(days.items(), key=lambda kv: kv[1][1])
        wob = (tot - best[1][1]) / (n - best[1][0])
        share = best[1][1] / tot if tot > 0 else float("nan")
        out.append(f"{rule:22s} lots {n} R {tot:+.1f} avg {tot/n:+.3f} w/o best day {wob:+.3f} best-day share "
                   f"{'n/a (total<0)' if tot <= 0 else f'{share:.0%}'} day t {robust.day_t_daily(days):+.2f} "
                   f"w/o top2 {robust.wo_top_days(days, 2):+.3f}")
(O / "extra_post_arena.txt").write_text("\n".join(out) + "\n")
print("\n".join(out))
