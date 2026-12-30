# Educational only — not financial advice
"""KH-04 costs skeptic, step 6: is a direction lean hiding behind the unhedged trade form? POST-HOC, counted (10 rows).
Source: bar study on 2-year history bars / Live session bars; not Live trades. NOTE: rows B6 / B7 on the HOLDOUT are
registered cells that were NOT frozen for the holdout; they are read here once, after the holdout was scored, as a
labelled post-hoc look and cannot pass anything."""
from __future__ import annotations

import io

import pandas as pd

from skeptic_costs_common import OUT, SK, day_stats, fmt

BUF = io.StringIO()


def P(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    BUF.write(s + "\n")


def main():
    d = pd.read_parquet(f"{SK}/merged.parquet")
    for blk in ("dev", "holdout"):
        x = d[(d.split == blk) & d.REP5]
        for sd, nm in ((1, "B6 prior side up, excess e_90 (ATR)"), (-1, "B7 prior side down, excess e_90 (ATR)")):
            P(blk, nm, fmt(day_stats(x[x.last_side == sd], "e90"), dec=4))
        xx = d[d.split == blk]
        for sd, t, nm in ((-1, "l", "T-REV long (prior down) minus blind long of no-history names, gross R"),
                          (1, "s", "T-REV short (prior up) minus blind short of no-history names, gross R")):
            a = xx[xx.REP5 & (xx.last_side == sd) & xx[f"my_{t}_ok"]].groupby("session")[f"my_{t}_gross_R"].mean()
            b = xx[(xx.CNT5 == 0) & xx[f"my_{t}_ok"]].groupby("session")[f"my_{t}_gross_R"].mean()
            P(blk, nm, fmt(day_stats((a - b).rename("v").reset_index(), "v")))
        if blk == "holdout":
            for tier, lab in (("2y", "2-year history bars"), ("live", "Live session bars")):
                P(blk, f"B7 on {lab}", fmt(day_stats(x[(x.last_side == -1) & (x.tier == tier)], "e90"), dec=4))
    open(f"{OUT}/06_out.txt", "w").write("Educational only — not financial advice\n" + BUF.getvalue())


if __name__ == "__main__":
    main()
