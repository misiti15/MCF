# Educational only — not financial advice
"""KH-06 costs skeptic, step 6: on the quote sample only - (a) C1 against other shortable names at the measured
quote (does the list's wider spread move the excess), (b) the WHO signal among names that are shortable AND pass
MCF's live spread gate (precision against the gate-passing base rate), (c) the capture funnel with the gate.
Sources: bar study (engine "KH-04 bar-return event study with costs") + "Alpaca SIP quotes sample". POST-HOC."""
from __future__ import annotations

import io

import numpy as np
import pandas as pd

from skeptic_costs_common import HEAD, OUT, SK, day_stats, fmt, lr8_vec, ser_stats

BUF = io.StringIO()


def P(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    BUF.write(s + "\n")


x = pd.read_parquet(f"{SK}/quote_rows.parquet")
st = x.ts_stopped.to_numpy()
ex = np.where(st, x.ts_fill, x.px90).astype(float)
lr = np.empty(len(x))
for s, ix in x.reset_index(drop=True).groupby("session").indices.items():
    lr[ix] = lr8_vec(np.full(len(ix), -1), x.p_e.to_numpy(float)[ix], ex[ix], st[ix], s)
x["cross_R"] = (x.hs_e_bp * x.p_e + np.where(st, 0.0, x.hs_x_bp2 * x.px90)) / 1e4 / x.one_r
x["Q1"] = x.ts_gross_R - x.cross_R - lr / x.one_r
for blk in ("holdout", "dev"):
    d = x[(x.blk == blk)]
    ev, ct = d[d.grp == "ev"], d[d.grp == "ctrl"]
    P(f"\n===== {blk.upper()} (quote sample: {len(ev)} C1 events, {len(ct)} other shortable names, {d.session.nunique()} sessions) =====")
    P("## a. C1 minus other shortable names of the same session (a plain random short, not the registered matched one)")
    for col, lab in (("ts_gross_R", "before costs"), ("ts_R_strict", "LR8-strict"), ("Q1", "measured quote Q1"), ("cross_R", "crossing charged (R)")):
        g = d[d.grp.isin(["ev", "ctrl"])].groupby(["session", "grp"])[col].mean().unstack()
        P(f"  {lab:22s} C1 {g.ev.mean():+.3f} | others {g.ctrl.mean():+.3f} | difference:", fmt(ser_stats(g.ev - g.ctrl)))
    P("## b. WHO among names that are shortable AND pass the live spread gate")
    for lab, m in (("gate pass", ~d.gate_fail), ("gate fail", d.gate_fail)):
        e, c = ev[m.loc[ev.index]], ct[m.loc[ct.index]]
        P(f"  {lab}: C1 events {len(e)} -> on the down list {100 * e.y_dn950.mean():.1f}%, on the up list {100 * e.y_up950.mean():.1f}% | other shortable names {len(c)} -> down list {100 * c.y_dn950.mean():.2f}%, up list {100 * c.y_up950.mean():.2f}%")
    g = ev.assign(p=~ev.gate_fail).groupby("session").apply(lambda t: pd.Series({"prec_pass": 100 * t.y_dn950[t.p].mean() if t.p.any() else np.nan, "prec_fail": 100 * t.y_dn950[~t.p].mean() if (~t.p).any() else np.nan}), include_groups=False)
    P("  precision, gate-pass minus gate-fail C1 events (points, paired by session):", fmt(ser_stats(g.prec_pass - g.prec_fail), 2))
    P("  precision of gate-passing C1 events (per-session mean, %):", fmt(ser_stats(g.prec_pass), 2))
    P("## c. capture funnel with the gate (sample shares applied to the registered counts)")
    hit = ev[ev.y_dn950]
    room = hit[4 * hit.dn950_left_atr >= 1]
    P(f"  flagged shortable down-movers in the sample {len(hit)} | pass the gate {100 * (~hit.gate_fail).mean():.1f}% | with >= 1R left {100 * len(room) / len(hit):.1f}% | both {100 * (~room.gate_fail).sum() / len(hit):.1f}%")
    P(f"  their short at Q1: all hits", fmt(day_stats(hit, "Q1")), "| gate-passing hits", fmt(day_stats(hit[~hit.gate_fail], "Q1")))
    P(f"  gate-passing C1 events at Q1 by outcome: hit {hit[~hit.gate_fail].Q1.mean():+.3f} (n {int((~hit.gate_fail).sum())}) | miss {ev[~ev.y_dn950 & ~ev.gate_fail].Q1.mean():+.3f} (n {int((~ev.y_dn950 & ~ev.gate_fail).sum())})")
open(f"{OUT}/06_out.txt", "w").write(HEAD + "\n" + BUF.getvalue())
