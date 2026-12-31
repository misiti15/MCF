# Educational only — not financial advice
"""KH-06 costs skeptic, step 5 (no network): survivorship of the universe against today's asset list, stop size
(tight stops), engine level against the Live record quoted in DISPATCH (sanity only: different populations), and
the side-specific cost of being short on the registered lists. POST-HOC, counted. Bar study, engine "KH-04
bar-return event study with costs"."""
from __future__ import annotations

import io

import numpy as np
import pandas as pd

from skeptic_costs_common import HEAD, OUT, SK, day_stats, fmt, load_block, ser_stats, sessions

BUF = io.StringIO()


def P(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    BUF.write(s + "\n")


ses = sessions()
a = pd.read_parquet(f"{SK}/assets_now.parquet")
act = set(a[a.tradable].symbol)
for blk in ("dev", "holdout"):
    u = load_block(blk)
    u["expost"] = u.session.map(ses.expost_type)
    u["S950"] = u.session.map(ses.S950)
    P(f"\n===== {blk.upper()} =====")
    P("## survivorship: universe rows whose symbol is not in today's (2026-12-31) active tradable list, by bar tier")
    for t, d in u.groupby("tier"):
        P(f"  tier {t}: rows {len(d):,} | not active today {100 * (~d.symbol.isin(act)).mean():.2f}% | D25 rows not active today {100 * (~d[d.y_dn950].symbol.isin(act)).mean():.2f}%"
          f" | D25 a session shortable {d[d.y_dn950 & d.shortable950].groupby('session').size().mean():.1f}")
    e = u[u.ev].copy()
    e["r_bp"] = e.one_r / e.p_e * 1e4
    P("## stop size of C1 events (1R = 0.25 x ATR14)")
    P("  1R < 50 bp:", f"{100 * (e.r_bp < 50).mean():.1f}%", "| 50-100:", f"{100 * ((e.r_bp >= 50) & (e.r_bp < 100)).mean():.1f}%", "| >= 100:", f"{100 * (e.r_bp >= 100).mean():.1f}%")
    for lab, m in (("1R < 50 bp", e.r_bp < 50), ("1R 50-100 bp", (e.r_bp >= 50) & (e.r_bp < 100)), ("1R >= 100 bp", e.r_bp >= 100)):
        P(f"  C1 {lab}: gross {day_stats(e[m], 'ts_gross_R')['avg']:+.3f} | LR8-strict", fmt(day_stats(e[m], "ts_R_strict")), "| stop rate", round(e[m].ts_stopped.mean(), 2))
    P("## engine level against Live (sanity; Live = setups' short trades, here = every shortable name / the list)")
    sh = u[u.shortable950 & u.ts_valid]
    for t in sorted(u.tier.unique()):
        for lab, col, val in (("ex-post up (description)", "expost", "up"),):
            d = sh[(sh.tier == t) & (sh[col] == val)]
            if len(d):
                P(f"  tier {t}, {lab}: ALL shortable names short LR8", fmt(day_stats(d, "ts_R_lr8")))
                P(f"  tier {t}, {lab}: C1 LR8                       ", fmt(day_stats(e[(e.tier == t) & (e[col] == val)], "ts_R_lr8")))
    P("  Live reference (DISPATCH row 1, research/bdi/upshort_1222): Live arena shorts on up days -0.471R, 4,647 trades, 15 sessions, w/o best day -0.543, day t -3.51")
    P("## long side of the same events (is the loss a short-side loss or a two-stop loss)")
    P("  C1 events LONG  gross", fmt(day_stats(e, "tl_gross_R")))
    P("  C1 events SHORT gross", fmt(day_stats(e, "ts_gross_R")))
    P("  both stops: sum per event", fmt(day_stats(e.assign(b=e.tl_gross_R + e.ts_gross_R), "b")))
open(f"{OUT}/05_out.txt", "w").write(HEAD + "\n" + BUF.getvalue())
