"""KH-15 analyst C, row 8 (C1 coverage of the day catalogue).  DEV-score only.  Educational only - not financial advice."""
import numpy as np, pandas as pd
from common import *

u = p0_units(["n_ranked", "n_y1", "n_tagged"])
dc = rd("daycat15_dev")
sh = rd("shocks15_dev", ["session"])
sess = sorted(dc.session.unique())
print("day-list sessions", len(sess), "rows/session", dc.groupby("session").size().describe()[["min", "max"]].tolist())
dc["row"] = np.arange(len(dc))
dc["is_member"] = dc.group.isin(KEPT)
out, rows = [], {}
den = dc.groupby("session").size()
# (i) ceiling
c_i = dc.groupby("session").is_member.sum()
rows["i_member_of_7_groups"] = (c_i, "members among the day's 50")
# tags joined to day-list rows
j = dc.merge(u[["session", "symbol", "t", "event_id"]], on=["session", "symbol"])
j["before"] = (j.t >= j.m_dec - 90) & (j.t <= j.m_dec)
j["inside"] = (j.t > j.m_dec) & (j.t < j.m_ext)
j["after"] = j.t >= j.m_ext
j["early"] = j.t < j.m_dec - 90
cnt = lambda m: j[m].groupby("session").row.nunique().reindex(sess).fillna(0)
rows["any_tag_that_session (level beside)"] = (cnt(np.ones(len(j), bool)), "")
rows["ii_tagged_before_the_move"] = (cnt(j.before), "")
rows["iii_tagged_inside_the_move"] = (cnt(j.inside), "")
rows["ii_or_iii"] = (cnt(j.before | j.inside), "")
rows["tag only after the extreme (level beside)"] = (j[j.after].groupby("session").row.nunique().reindex(sess).fillna(0) * 0 +
    (j.groupby("row").agg(session=("session", "first"), a=("after", "all")).query("a").groupby("session").size().reindex(sess).fillna(0)), "")
for k, (c, _) in rows.items():
    share = (c.reindex(sess).fillna(0) / den * 100)
    r = sess_stats(share, n=int(c.sum()), label="C1 " + k, unit="% of the day's 50")
    r["count_per_session"] = float(c.reindex(sess).fillna(0).mean())
    out.append(r)
# expected (ii) / (iii) from the lane-A control minutes, in tag instances (event x day-list row)
cm = rd("ctrlmin15_dev", ["session", "event_id", "t_ctl", "tag_kind", "is_event", "group"])
cm = cm[(cm.tag_kind == "fund_only") & cm.is_event & cm.group.isin(KEPT)]
ev_ok = set(cm.event_id)
ja = j[j.event_id.isin(ev_ok)]
act_b = ja[ja.before].groupby("session").size().reindex(sess).fillna(0)
act_i = ja[ja.inside].groupby("session").size().reindex(sess).fillna(0)
jc = ja[["session", "row", "event_id", "m_dec", "m_ext"]].merge(cm[["event_id", "t_ctl"]], on="event_id")
nct = cm.groupby("event_id").size()
jc["w"] = 1.0 / jc.event_id.map(nct)
jc["before"] = (jc.t_ctl >= jc.m_dec - 90) & (jc.t_ctl <= jc.m_dec)
jc["inside"] = (jc.t_ctl > jc.m_dec) & (jc.t_ctl < jc.m_ext)
exp_b = (jc.w * jc.before).groupby(jc.session).sum().reindex(sess).fillna(0)
exp_i = (jc.w * jc.inside).groupby(jc.session).sum().reindex(sess).fillna(0)
for nm, a, e, post in (("ii before: actual - expected at control minutes (tag instances / 50)", act_b, exp_b, ""),
                       ("iii inside: actual - expected at control minutes (POST-HOC)", act_i, exp_i, "posthoc")):
    r = sess_stats((a - e) / 50 * 100, n=int(a.sum()), label="C1 " + nm, unit="pts of the day's 50")
    r.update(actual_per_session=float(a.mean()), expected_per_session=float(e.mean()), ratio=float(a.sum() / e.sum()),
             events_with_controls=len(ev_ok), events=u.event_id.nunique())
    out.append(r)
# (iv) share of the event label's movers at the shock minute that are tagged members
e = u.groupby(["session", "event_id"]).agg(hits=("y", "sum"), n=("y", "size"), n_y1=("n_y1", "first"), n_ranked=("n_ranked", "first"))
e["share"] = e.hits / e.n_y1 * 100
e["width"] = e.n / e.n_ranked * 100
ps = e.groupby("session")[["share", "width"]].mean()
r = sess_stats(ps.share, n=int(e.hits.sum()), label="C1 iv share of the ~50 next-90-minute movers that are tagged members (per event)", unit="%")
r.update(tagged_share_of_ranked_names=float(ps.width.mean()), hits_per_event=float(e.hits.mean()), movers_per_minute=float(e.n_y1.mean()),
         events=len(e), events_with_zero_hits=float((e.hits == 0).mean()))
out.append(r)
r = sess_stats(ps.share - ps.width, n=int(e.hits.sum()), label="C1 iv minus the tagged share of ranked names (same events)", unit="pts")
out.append(r)
# by group (breakdown of C1: 'which groups')
bg = []
for g in KEPT:
    d = dc[dc.group == g]; jg = j[j.group == g]
    ug = u[u.group == g]; eg = e.loc[e.index.get_level_values("event_id").isin(set(ug.event_id))]
    bg.append(dict(group=g, ceiling_rows_per_session=len(d) / len(sess), ceiling_pct=len(d) / len(dc) * 100,
                   before_rows_per_session=jg[jg.before].row.nunique() / len(sess),
                   inside_rows_per_session=jg[jg.inside].row.nunique() / len(sess),
                   before_pct_of_groups_movers=jg[jg.before].row.nunique() / max(len(d), 1) * 100,
                   events=ug.event_id.nunique(), sessions_with_event=ug.session.nunique(), tagged_per_event=len(ug) / ug.event_id.nunique(),
                   hits_per_event=float(eg.hits.mean()), hit_rate_pct=float(ug.y.mean() * 100),
                   iv_share_pct=float(eg.share.mean()), width_pct=float(eg.width.mean())))
bg = pd.DataFrame(bg)
# share of the day's 50 by kind / non-members
kinds = (dc.assign(k=np.where(dc.is_member, "member of the 7 groups", np.where(dc.kind == "STOCK", "other STOCK", np.where(dc.kind.fillna("") == "", "no class", "fund / leveraged / other class"))))
         .groupby("k").size() / len(dc) * 100).round(2).to_dict()
# clock: when do the day's moves start, when are shocks
ev = u.drop_duplicates("event_id")
clock = {"events_0950_0959_pct": float((ev.t < 30).mean() * 100), "events_before_1030_pct": float((ev.t < 60).mean() * 100),
         "daylist_m_dec_0950_pct": float((dc.m_dec == 20).mean() * 100), "daylist_m_dec_before_1030_pct": float((dc.m_dec < 60).mean() * 100),
         "member_movers_m_dec_before_1030_pct": float((dc[dc.is_member].m_dec < 60).mean() * 100)}
o = pd.DataFrame(out)
save("c1_coverage.csv", o.round(4)); save("c1_by_group.csv", bg.round(3)); save("c1_extra.json", {"kinds_pct_of_day_50": kinds, "clock": clock})
pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 90)
print(o[["cell", "n", "sessions", "avg", "wo_best", "wo_top2", "best_share", "day_t", "carry_t"]].round(3).to_string())
print(o.drop(columns=["cell", "n", "sessions", "avg", "wo_best", "wo_top2", "best_share", "day_t", "carry_t", "unit", "best_day", "sd", "pos_days"]).round(3).to_string())
print(bg.round(2).to_string()); print(kinds); print(clock)
