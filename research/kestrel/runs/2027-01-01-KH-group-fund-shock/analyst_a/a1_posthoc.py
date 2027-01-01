"""KH-15 analyst A: extra post-hoc lines (exploratory, counted, never finalists). Educational only - not financial advice.
PH9-PH11: a control with NO forward-window overlap: the same group's members at OTHER funds' event minutes of the
same session, at least 91 minutes away, with no 3-sigma minute of the group's own fund within 30 minutes.
PH12-PH13: tag-minute hit rate and control-minute hit rate, each against its minute's base rate."""
import json
import numpy as np
import pandas as pd
from a1_common import SCR, GROUPS, stats, load_events

ev, cm = load_events()
sh = pd.read_parquet(f"{SCR}/shocks15_dev.parquet", columns=["session", "group", "t"])
fo = ev[(ev.tag_kind == "fund_only") & ev.group.isin(GROUPS) & (ev.n_ctl.fillna(0) > 0)].copy()
p = pd.read_parquet(f"{SCR}/pool15_dev.parquet", columns=["session", "t", "symbol", "group", "y", "n_ranked", "n_y1"])
assert p.session.max() <= "2026-05-21"
base = p.groupby(["session", "t"]).agg(n_ranked=("n_ranked", "first"), n_y1=("n_y1", "first")).reset_index()
gm = p[p.group.isin(GROUPS)].groupby(["session", "group", "t"]).agg(nm=("y", "size"), h=("y", "sum")).reset_index()
own = {k: np.sort(v.t.values) for k, v in sh.groupby(["session", "group"])}
rows = []
for (s, g), d in gm.groupby(["session", "group"]):
    o = own.get((s, g), np.array([]))
    e = fo[(fo.session == s) & (fo.group == g)]
    for r in e.itertuples():
        c = d[(abs(d.t - r.t) >= 91)]
        if len(o):
            c = c[np.array([np.abs(o - x).min() > 30 for x in c.t.values], dtype=bool)]
        c = c[c.nm >= 8]
        if not len(c):
            rows.append((r.event_id, np.nan, np.nan, np.nan, 0)); continue
        hr = 100.0 * c.h / c.nm
        rows.append((r.event_id, hr.mean(), hr[c.t < r.t].mean(), hr[c.t > r.t].mean(), len(c)))
x = pd.DataFrame(rows, columns=["event_id", "hr_far", "hr_far_before", "hr_far_after", "n_far"])
fo = fo.merge(x, on="event_id", how="left")
b = base.rename(columns={"n_ranked": "nr", "n_y1": "ny"})
fo = fo.merge(b, on=["session", "t"], how="left"); fo["base_t"] = 100.0 * fo.ny / fo.nr
OUT = []
def cell(e, col, label):
    e = e[e[col].notna()]
    r = stats(e.groupby("session")[col].mean(), label, n_events=int(len(e)), n_units=int(e.n_tagged.sum()))
    r["hr_t"] = float(e.groupby("session").hr_t.mean().mean()); OUT.append(r)
fo["d_far"] = fo.hr_t - fo.hr_far; fo["d_far_b"] = fo.hr_t - fo.hr_far_before; fo["d_far_a"] = fo.hr_t - fo.hr_far_after
fo["d_base"] = fo.hr_t - fo.base_t; fo["d_ctl_base"] = fo.hr_ctl - fo.base_ctl
cell(fo, "d_far", "PH9 vs same members at other funds' event minutes >= 91 min away (no window overlap)")
cell(fo, "d_far_b", "PH10 the same, control minutes before the shock only")
cell(fo, "d_far_a", "PH11 the same, control minutes after the shock only")
cell(fo, "d_base", "PH12 tagged members' hit rate minus the minute's base rate (precision vs base)")
cell(fo, "d_ctl_base", "PH13 the same members at the registered control minutes minus those minutes' base rate")
print("mean far-control hit rate", fo.groupby("session").hr_far.mean().mean(), "median far minutes", fo.n_far.median())
d = pd.DataFrame(OUT); d.to_csv("a1_posthoc_rows.csv", index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 90)
print(d[["cell", "events", "units", "sessions", "avg", "wo_best", "wo_top2", "best_day", "best_share", "day_t", "carry_t", "pos_days", "hr_t"]].round(3).to_string())
