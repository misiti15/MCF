"""KQ-07 skeptic 1, check 5: LR8 cost basis of the panel (Live, paper run 1, closed lots counted once).
Educational only - not financial advice.

Reads the scratch lot file /tmp/kq07/panel/lots.parquet (rebuild per code/kq07_build.py if gone). Checks that
data/setup_day.csv is the lot file aggregated once, that every lot carries a cost, and that cost per lot (raw R minus
R after LR8 costs) has no step at 2026-11-12 (journal basis change; earlier lots are re-costed with LR8) or at
2026-12-02 (ARENA: 1R halved). Descriptive only. Run: PYTHONDONTWRITEBYTECODE=1 python3 code/s1_costs.py
"""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kq07_load import load_setup_day, load_lots  # noqa: E402

L = load_lots(); L = L[L.dup == 0].copy()
L["cost"] = L.r_gross - L.r
g = L.groupby(["setup", "date", "pool"]).agg(n=("r", "size"), s=("r", "sum")).reset_index()
m = load_setup_day(pool="all").merge(g, on=["setup", "date", "pool"], how="outer", indicator=True)
out = dict(rows=len(m), unmatched=int((m._merge != "both").sum()), max_lot_count_diff=float((m.n_lots - m.n).abs().max()),
           max_mean_r_diff=float((m.mean_r - m.s / m.n).abs().max()), lots=len(L), lots_cost_not_positive=int((L.cost <= 1e-9).sum()),
           raw_equals_journal_share=float(((L.r_gross - L.r_journal_raw).abs() < 1e-6).mean()))
A = L[L.pool == "arena"]
era = np.select([A.date < "2026-11-12", A.date < "2026-12-02"], ["before 11-12 (re-costed)", "11-12..12-01"], "since ARENA 12-02")
out["arena_cost_per_lot_mean_by_era"] = A.groupby(era).cost.mean().round(4).to_dict()
out["arena_cost_per_lot_median_by_era"] = A.groupby(era).cost.median().round(4).to_dict()
days = sorted(A.date.unique()); i = days.index("2026-11-12")
for r in ("stop", "target", "flatten"):
    a = A[A.date.isin(days[i - 5:i]) & (A.exit_reason == r)].groupby("setup").cost.agg(["size", "median"])
    b = A[A.date.isin(days[i:i + 5]) & (A.exit_reason == r)].groupby("setup").cost.agg(["size", "median"])
    q = a.join(b, lsuffix="_pre", rsuffix="_post", how="inner"); q = q[(q.size_pre >= 10) & (q.size_post >= 10)]
    out[f"within_setup_{r}_5_sessions_each_side_of_1112"] = dict(setups=len(q), median_pre=round(float(q.median_pre.median()), 4),
                                                                median_post=round(float(q.median_post.median()), 4), n_lower_after=int((q.median_post < q.median_pre).sum()))
(Path(__file__).resolve().parent.parent / "results" / "s1_costs.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
