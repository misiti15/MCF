"""GW5 fwdselect step 3: pass-bar summary (PREREG.md). cd /home/user/MCF && python <this> <out dir>
Educational only - not financial advice."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

O = Path(sys.argv[1])
F = pd.read_csv(O / "folds.csv")
B = pd.read_csv(O / "book_daily.csv")
res = {}
lines = []
for view in ("V1", "V2"):
    for top in (10, 20):
        W = F[(F.view == view) & (F.kind == "week")]
        ref = W[W.rule == "REF_all"].set_index("cut")
        ref_rpl = ref.R.sum() / ref.lots.sum()
        c = W[(W.rule == "R0_C20") & (W.top == top)].set_index("cut")
        Dv = B[(B.view == view) & (B.kind == "day") & (B.top == top)]
        cday = Dv[Dv.rule == "R0_C20"].set_index("date").R
        Wd = B[(B.view == view) & (B.kind == "week") & (B.top == top)]
        lines.append(f"\n## {view} top-{top}  (all-eligible reference, WEEK folds: {ref.R.sum():+.1f}R / {int(ref.lots.sum())} lots"
                     f" = {ref_rpl:+.3f}/lot)")
        lines.append("| rule | WEEK R | lots | R/lot | weeks R/lot > C20 | mean rho (WEEK) | DAY book R | DAY diff vs C20 mean | t | green days (WEEK book, report only) |")
        lines.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
        for rule in sorted(W.rule.unique()):
            if rule == "REF_all":
                continue
            x = W[(W.rule == rule) & (W.top == top)].set_index("cut")
            rpl = x.R / x.lots.replace(0, np.nan)
            crpl = c.R / c.lots.replace(0, np.nan)
            wins = int((rpl.fillna(0) > crpl.fillna(0)).sum())
            dd = Dv[Dv.rule == rule].set_index("date").R
            diff = (dd - cday).dropna()
            t = diff.mean() / (diff.std(ddof=1) / np.sqrt(len(diff))) if diff.std() > 0 else np.nan
            wk = Wd[Wd.rule == rule]
            gd = f"{int((wk.R > 0).sum())}/{int((wk.lots > 0).sum())} (of {len(wk)})"
            rho = x.rho.mean()
            res[f"{view}|{top}|{rule}"] = dict(week_R=round(x.R.sum(), 2), lots=int(x.lots.sum()),
                                               rpl=round(x.R.sum() / x.lots.sum(), 4), wins=wins, rho=round(rho, 3),
                                               day_R=round(dd.sum(), 2), day_diff=round(diff.mean(), 3), t=round(t, 2))
            lines.append(f"| {rule} | {x.R.sum():+.1f} | {int(x.lots.sum())} | {x.R.sum()/x.lots.sum():+.3f} | "
                         f"{wins}/7 | {rho:+.3f} | {dd.sum():+.1f} | {diff.mean():+.3f} | {t:+.2f} | {gd} |")
        res[f"{view}|ref"] = dict(R=round(ref.R.sum(), 2), lots=int(ref.lots.sum()), rpl=round(ref_rpl, 4))
# per-week table V1 top-10
W = F[(F.view == "V1") & (F.kind == "week") & (F.top.isin([0, 10]))]
pv = W.assign(rpl=W.R / W.lots.replace(0, np.nan)).pivot_table(index="cut", columns="rule", values="R")
lines.append("\n## V1 top-10 next-week R by fold (REF_all = every eligible setup)\n")
lines.append(pv.round(1).to_string())
rho = F[(F.kind == "week") & (F.top == 10)].pivot_table(index=["view", "cut"], columns="rule", values="rho")
lines.append("\n## Spearman rho by WEEK fold (score vs next-week avg R per lot, setups with >= 5 next-week lots)\n")
lines.append(rho.round(2).to_string())
Dd = F[(F.kind == "day") & (F.top == 10)].groupby(["view", "rule"]).rho.agg(["mean", "count"]).round(3)
lines.append("\n## Spearman rho, DAY folds (>= 3 next-day lots)\n")
lines.append(Dd.to_string())
(O / "summary.md").write_text("\n".join(lines) + "\n")
(O / "summary.json").write_text(json.dumps(res, indent=1))
print("\n".join(lines))
