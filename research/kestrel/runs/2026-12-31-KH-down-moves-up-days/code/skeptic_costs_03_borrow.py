# Educational only — not financial advice
"""KH-06 costs skeptic, step 3: the borrow flag. One GET of Alpaca's asset list (today, 2026-12-31) against the
December-2026 snapshot the builder used (research/explorer/2026-12-26-B-tradable-shorts/results/classes.csv).
It cannot date the flag backwards; it shows (a) how stable it is over days, (b) what the 13.8% 'not in the
snapshot' rows are, and (c) C1 / capture if those rows are classed by today's list. POST-HOC, counted."""
from __future__ import annotations

import io
import os

import numpy as np
import pandas as pd

from skeptic_costs_common import HEAD, OUT, REPO_ROOT, SK, day_stats, fmt, load_block

BUF = io.StringIO()


def P(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    BUF.write(s + "\n")


a = pd.read_parquet(f"{SK}/assets_now.parquet")
a = a[a.tradable].drop_duplicates("symbol").set_index("symbol")
c = pd.read_csv(os.path.join(REPO_ROOT, "research", "explorer", "2026-12-26-B-tradable-shorts", "results", "classes.csv"))
c["etb"] = c.etb.astype(str).str.lower() == "true"
c = c.drop_duplicates("symbol").set_index("symbol")
j = c.join(a[["shortable", "easy_to_borrow"]], how="left")
P("snapshot symbols", len(c), "| in today's active list", int(j.shortable.notna().sum()), "| snapshot ETB", int(c.etb.sum()),
  "| ETB then, not ETB today", int((j.etb & (j.easy_to_borrow == False)).sum()), "| not ETB then, ETB today", int((~j.etb & (j.easy_to_borrow == True)).sum()))
for blk in ("dev", "holdout"):
    u = load_block(blk)
    u["etb_now"] = u.symbol.map(a.easy_to_borrow).fillna(False).astype(bool)
    u["in_now"] = u.symbol.isin(a.index)
    unk = u[~u.class_known]
    P(f"\n== {blk}: rows {len(u):,} | class unknown {100 * (~u.class_known).mean():.1f}% | of those: in today's list {100 * unk.in_now.mean():.1f}%, ETB today {100 * unk.etb_now.mean():.1f}%")
    t = u[u.top]
    P("top 50: class unknown", f"{100 * (~t.class_known).mean():.1f}%", "| of those ETB today", f"{100 * t[~t.class_known].etb_now.mean():.1f}%",
      "| D25 names class unknown", f"{100 * (~u[u.y_dn950].class_known).mean():.1f}%", "of those ETB today", f"{100 * u[u.y_dn950 & ~u.class_known].etb_now.mean():.1f}%")
    # wider shortable set: (known common & etb) OR (unknown class & ETB today), not restricted. Unknown-class rows may be funds:
    # the trade is still a short, the label 'common' is not claimed.
    u["short_wide"] = (u.shortable950 | (~u.class_known & u.etb_now & ~u.ssr950)) & u.ts_valid
    e0, e1 = u[u.ev], u[u.top & u.short_wide]
    P("C1 registered           LR8-strict:", fmt(day_stats(e0, "ts_R_strict")))
    P("C1 + unknown-class ETB-today names:", fmt(day_stats(e1, "ts_R_strict")))
    add = u[u.top & u.short_wide & ~u.ev]
    P("the added names alone:             ", fmt(day_stats(add, "ts_R_strict")), "| gross", f"{day_stats(add, 'ts_gross_R')['avg']:+.3f}")
    k = u.groupby("session").apply(lambda d: pd.Series({"flag_short": (d.y_dn950 & d.ev).sum(), "flag_short_wide": (d.y_dn950 & d.top & d.short_wide).sum(),
                                                         "d25_short": (d.y_dn950 & d.shortable950).sum(), "d25_short_wide": (d.y_dn950 & (d.shortable950 | (~d.class_known & d.etb_now & ~d.ssr950))).sum()}), include_groups=False)
    P("a session, of 25 down-movers:", k.mean().round(2).to_dict())
    # ETB then-vs-now flips among C1 events
    P("C1 events whose name is NOT easy to borrow today:", f"{100 * (~e0.etb_now).mean():.2f}%")
open(f"{OUT}/03_out.txt", "w").write(HEAD + "\n" + BUF.getvalue())
