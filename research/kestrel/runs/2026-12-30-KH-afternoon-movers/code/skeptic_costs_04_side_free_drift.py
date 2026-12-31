# Educational only — not financial advice
"""KH-05 costs skeptic, step 4 (POST-HOC description, cannot pass): the post-hoc holdout trade forms show both SHORT
forms above both LONG forms before costs. Is that the morning direction (no: it is the same in both forms) or a
side-free drift of the ranked names from 12:01 to the close? Rows: SPY-hedged and raw move 12:01 open -> 15:54 close
(ATR units, the builder's adjcl / rawcl) of the top 50, of all other eligible names, and the difference.
Bar study on 2-year history bars / Live session bars; not Live trades."""
import io

import pandas as pd

from skeptic_costs_common import OUT, fmt, load_block, ser_stats

buf = io.StringIO()
n = 0
for blk in ("dev", "holdout"):
    u = load_block(blk)
    u = u[u.validcl & (u.p_e > 0)]
    for col, nm in (("adjcl", "SPY-hedged"), ("rawcl", "raw")):
        a = u[u.top].groupby("session")[col].mean()
        b = u[~u.top].groupby("session")[col].mean()
        for lab, s in ((f"top 50 {nm} move (ATR)", a), (f"other eligible names {nm} (ATR)", b), (f"top 50 minus others, {nm} (ATR)", a - b)):
            line = f"{blk:7s} {lab:42s} {fmt(ser_stats(s), dec=4)}"
            print(line); buf.write(line + "\n"); n += 1
        if blk == "holdout":
            for t in ("2y", "live"):
                ses = u[u.tier == t].session.unique()
                line = f"{blk:7s} tier {t}: top 50 minus others, {nm} (ATR)      {fmt(ser_stats((a - b).reindex(ses)), dec=4)}"
                print(line); buf.write(line + "\n"); n += 1
buf.write(f"post-hoc rows: {n}\n")
open(f"{OUT}/04_out.txt", "w").write("Educational only — not financial advice\n" + buf.getvalue())
print("post-hoc rows", n)
