"""KH-15 analyst A: row 2 (A1, tag minute vs random same-session minutes) + its registered descriptions
+ labelled post-hoc sensitivity lines. Educational only - not financial advice. DEV-score only."""
import json
import numpy as np
import pandas as pd
from scipy import stats as st
from a1_common import SCR, GROUPS, stats, load_events

OUT = []
ev, cm = load_events()
u = pd.read_parquet(f"{SCR}/units15_dev.parquet",
                    columns=["session", "event_id", "tag_kind", "group", "symbol", "t", "y", "is_event", "z1", "z1_bin",
                             "n_ranked", "n_y1"])
# minute base rate at the tag minute (all ranked E(s) names)
b = u.groupby("event_id").agg(n_ranked=("n_ranked", "first"), n_y1=("n_y1", "first"))
ev = ev.merge(b, left_on="event_id", right_index=True, how="left")
ev["base_t"] = 100.0 * ev.n_y1 / ev.n_ranked

# --- check: n_hits_t / n_tagged against the unit file
chk = u[u.tag_kind != "rot"].groupby("event_id").agg(n=("y", "size"), h=("y", "sum"))
m = ev.set_index("event_id").join(chk)
check = dict(events=int(len(m)), n_tagged_mismatch=int((m.n != m.n_tagged).sum()), hits_mismatch=int((m.h != m.n_hits_t).sum()))


def cell(e, label, col="d"):
    e = e[e[col].notna()]
    per = e.groupby("session")[col].mean()
    r = stats(per, label, n_events=int(len(e)), n_units=int(e.n_tagged.sum()))
    lv = e.groupby("session").agg(hr_t=("hr_t", "mean"), hr_ctl=("hr_ctl", "mean"), base_t=("base_t", "mean"),
                                  base_ctl=("base_ctl", "mean"), ev=("d", "size"), names=("n_tagged", "sum"),
                                  hits=("n_hits_t", "sum"))
    r.update(hr_t=float(lv.hr_t.mean()), hr_ctl=float(lv.hr_ctl.mean()), base_t=float(lv.base_t.mean()),
             base_ctl=float(lv.base_ctl.mean()), ratio_ctl=float(lv.hr_t.mean() / lv.hr_ctl.mean()),
             ratio_base=float(lv.hr_t.mean() / lv.base_t.mean()), ev_per_sess=float(lv.ev.mean()),
             ev_per_sess_med=float(lv.ev.median()), names_per_sess=float(lv.names.mean()),
             names_per_sess_med=float(lv.names.median()), hits_per_sess=float(lv.hits.mean()),
             unit_hr_t=float(100.0 * e.n_hits_t.sum() / e.n_tagged.sum()),
             unit_hr_ctl=float(100.0 * e.ctl_hits.sum() / e.ctl_members.sum()))
    OUT.append(r)
    return r


fo_all = ev[(ev.tag_kind == "fund_only") & ev.group.isin(GROUPS)]
fo = fo_all[fo_all.n_ctl.fillna(0) > 0]
counts = dict(fund_only_events=int(len(fo_all)), dropped_no_control=int(len(fo_all) - len(fo)), scored=int(len(fo)),
              sessions_good=175, sessions_with_event=int(fo.session.nunique()),
              ctl_minutes_per_event=fo.n_ctl.value_counts().sort_index().to_dict())

# ---- registered: row 2 (configuration 1 of this lane)
A1 = cell(fo, "A1 pooled fund-only (row 2, REGISTERED)")
n = A1["sessions"]
bar = float(st.t.ppf(1 - 0.05 / 3, n - 1)); lead = float(st.t.ppf(0.95, n - 1))
mde = (bar + 0.84) * A1["sd"] / np.sqrt(n)
mde141 = (2.15 + 0.84) * A1["sd"] / np.sqrt(141)

# ---- registered description of row 2: by clock third (equal-width thirds of 09:50..14:24) and by group
thirds = {"09:50-11:21": (20, 111), "11:22-12:53": (112, 203), "12:54-14:24": (204, 294)}
for k, (a, z) in thirds.items():
    cell(fo[(fo.t >= a) & (fo.t <= z)], f"clock third {k} (description of row 2)")
for g in GROUPS:
    cell(fo[fo.group == g], f"group {g} (description of row 2)")
# leave-one-group-out arithmetic (no new cell: pooled A1 without each group)
logo = {g: float(fo[fo.group != g].groupby("session").d.mean().mean()) for g in GROUPS}

# ---- A1 levels beside rows 6 and 20 (those rows belong to lane B; levels only)
jt = ev[(ev.tag_kind == "joint") & ev.group.isin(GROUPS) & (ev.n_ctl.fillna(0) > 0)]
cell(jt, "J1 joint SPY-jolt minutes, A1 levels (beside row 6)")
bt = ev[(ev.tag_kind == "btc") & (ev.n_ctl.fillna(0) > 0)]
cell(bt, "BT bitcoin apart, fund-only IBIT, A1 levels (beside row 20)")
cell(ev[(ev.tag_kind == "btc")& (ev.n_ctl.fillna(0) > 0) & (~ev.joint)], "BT check: btc rows not joint (same cell if equal)")

# ---- post-hoc, exploratory, counted (none can be a finalist)
PH = len(OUT)
cell(fo[fo.group != "HOME"], "PH1 without HOME (per-block presence ruling)")
fo = fo.assign(d_before=fo.hr_t - fo.hr_ctl_before, d_after=fo.hr_t - fo.hr_ctl_after)
cell(fo, "PH2 control minutes before the shock only", col="d_before")
cell(fo, "PH3 control minutes after the shock only", col="d_after")
cell(fo[fo.t >= 30], "PH4 without 09:50-09:59 events")
cell(fo[~(((fo.t >= 30) & (fo.t <= 35)) | ((fo.t >= 270) & (fo.t <= 275)))], "PH5 without 10:00-10:05 and 14:00-14:05 events")
fo2 = fo.assign(d_base=(fo.hr_t - fo.base_t) - (fo.hr_ctl - fo.base_ctl))
cell(fo2, "PH6 both sides net of their minute's base rate", col="d_base")
# PH7: unit-weighted session value (sum hits / sum names at t minus the same at control minutes)
g = fo.groupby("session")
pu = 100.0 * (g.n_hits_t.sum() / g.n_tagged.sum() - g.ctl_hits.sum() / g.ctl_members.sum())
r = stats(pu, "PH7 unit-weighted per session", n_events=int(len(fo)), n_units=int(fo.n_tagged.sum())); OUT.append(r)
# PH8: tag-minute hit rate by the member's own shock-minute move (z1 bin), against the event's all-member control rate
uu = u[(u.tag_kind == "fund_only") & u.event_id.isin(fo.event_id)].merge(
    fo[["event_id", "hr_ctl", "base_t"]], on="event_id")
uu["zb"] = pd.cut(uu.z1, [-1, 1, 2, 3, 1e9], labels=["z1 0-1", "z1 1-2", "z1 2-3", "z1 3+"], right=False)
z1rows = []
for k, d in uu.groupby("zb", observed=True):
    e = d.groupby(["session", "event_id"]).agg(hr=("y", "mean"), hr_ctl=("hr_ctl", "first"), n=("y", "size")).reset_index()
    e["d"] = 100.0 * e.hr - e.hr_ctl
    per = e.groupby("session").d.mean()
    r = stats(per, f"PH8 {k}: members' tag-minute hit rate minus the event's all-member control rate",
              n_events=int(len(e)), n_units=int(len(d)))
    r.update(hr_t=float(100.0 * e.groupby("session").hr.mean().mean()), hr_ctl=float(e.groupby("session").hr_ctl.mean().mean()),
             unit_hr_t=float(100.0 * d.y.mean()), share_units=float(len(d) / len(uu)))
    OUT.append(r); z1rows.append(r)

# coverage-style levels: tagged hits vs the ~50 movers at that minute
fo["share_of_50"] = 100.0 * fo.n_hits_t / fo.n_y1
lev = dict(share_of_minute_movers_tagged=float(fo.groupby("session").share_of_50.mean().mean()),
           hits_per_event=float(fo.n_hits_t.mean()), names_per_event=float(fo.n_tagged.mean()),
           names_per_event_med=float(fo.n_tagged.median()), events_zero_hits=float((fo.n_hits_t == 0).mean()))

res = dict(note="Educational only - not financial advice. KH-15 analyst A, DEV-score bar study (2-year history bars).",
           check=check, counts=counts, verdict_bar=bar, lead_bar=lead, mde_dev=float(mde), mde_holdout_141=float(mde141),
           leave_one_group_out=logo, levels=lev, registered_rows=PH, rows=OUT)
json.dump(res, open("a1_results.json", "w"), indent=1, default=str)
pd.DataFrame(OUT).to_csv("a1_rows.csv", index=False)
fo.groupby("session").d.mean().rename("a1_pts").to_csv("a1_per_session.csv")
pd.set_option("display.width", 260); pd.set_option("display.max_columns", 40); pd.set_option("display.max_colwidth", 70)
print(json.dumps({k: res[k] for k in ["check", "counts", "verdict_bar", "lead_bar", "mde_dev", "mde_holdout_141", "leave_one_group_out", "levels"]}, indent=1))
d = pd.DataFrame(OUT)
print(d[["cell", "events", "units", "sessions", "avg", "wo_best", "wo_top2", "best_day", "best_share", "day_t", "carry_t", "pos_days"]].round(3).to_string())
print(d[["hr_t", "hr_ctl", "base_t", "base_ctl", "ratio_ctl", "ratio_base", "ev_per_sess", "names_per_sess", "names_per_sess_med", "hits_per_sess", "unit_hr_t", "unit_hr_ctl"]].round(3).to_string())
