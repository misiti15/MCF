"""I16 / T3 Live: writes results/T3_live.md from the result tables (every number is read from a csv / log written by t3_live.py / t3_entry.py / t3_live_rules.py / t3_rule_changes.py /
fetch_live.py; nothing is typed in). Same layout idea as ../../ind-bb/code/t3_live_report.py (I14), shorter: tables first, few sentences, all of them built from the numbers.
usage: t3_live_report.py RESULTS      Educational only - not financial advice."""
import re, sys
from pathlib import Path
import numpy as np, pandas as pd
RES = Path(sys.argv[1]); rd = lambda n: pd.read_csv(RES / f"t3_live_{n}.csv")
M, PC, S, GR, DF, PS, RL, RC, TH, ZO = rd("main"), rd("primary_checks"), rd("splits"), rd("groups"), rd("uses_minus_not"), rd("per_setup"), rd("rules"), rd("rule_changes"), rd("thirds"), rd("zones")
LOG = (RES / "t3_live_entry_log.txt").read_text(); FLOG = (RES / "t3_live_fetch_log.txt").read_text()
C = pd.read_csv(RES / "t3_live_coverage.csv", index_col=0); E = pd.read_csv(RES / "t3_live_entry_coverage.csv", index_col=0)
NM = {"room": "room ahead (long: PDH - close, short: close - PDL, in daily ATRs)", "pos_side": "side x (position in yesterday's range - 0.5)", "dist_round_atr": "distance to the round price / daily ATR (unsigned)"}
f = lambda v, d=3: "n/a" if pd.isna(v) else f"{float(v):+.{d}f}"; g = lambda v, d=2: "n/a" if pd.isna(v) else f"{float(v):.{d}f}"; n_ = lambda v: "n/a" if pd.isna(v) else f"{int(float(v)):,}"; pc = lambda v: "n/a" if pd.isna(v) else f"{100 * float(v):.0f}%"
def m(src, x, grp): return M[(M.source == src) & (M.reading == x) & (M.group == grp)].iloc[0]
def chk(x, grp, key): return PC[(PC.reading == x) & (PC.group == grp) & PC.check.str.startswith(key)].iloc[0]
def sp(src, x, grp, key): q = S[(S.source == src) & (S.reading == x) & (S.group == grp) & (S.split == key)]; return q.iloc[0] if len(q) else None
def share(r): v = r.get("slope_best_day_share"); return "n/a (sign flips)" if pd.isna(v) or v > 1 or v < 0 else pc(v)
def tab(rows, head): return "\n".join(["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(str(x) for x in r) + " |" for r in rows]) + "\n"
L = []; w = L.append; fam = int(M.holm_family.max()); thin = bool(M.too_thin.any()); npass = int((M.wording == "passes").sum()); cl, cg = C["Live"], C["Live Graveyard"]; el, eg = E["Live"], E["Live Graveyard"]
w("Educational only — not financial advice\n"); w("# I16 Test 3 (Live part): prior-day high / low and round-number distance at entry, in our setups (Live and Live Graveyard)\n")
w("Report only. Rule 26: nothing here is a gate, a switch or a filter proposal, for any setup or group. Plan: `../PREREG.md` \"T3. In setups\". Sources are never pooled: **Live** (run kind \"paper\", closed trades "
  f"{cl['first']}..{cl['last']}, all testing accounts as one pool, LR8 cost basis) and **Live Graveyard** (own table). The 2-year screen is a separate part (another agent). "
  "Levels as the live code reads them: yesterday's high / low and the 14-day ATR from the daily bars before the session; close = the last complete 5-minute bar at the signal minute.\n")
pr_ = {(x, grp): m("Live", x, grp) for x in ("room", "pos_side") for grp in ("USES", "NOT")}; rn = {(src, grp): m(src, "dist_round_atr", grp) for src in ("Live", "Live Graveyard") for grp in ("USES", "NOT")}; LU = GR[(GR.source == "Live") & (GR.cut == "all")].set_index("group")
zc = ZO[ZO.source == "Live"].set_index(["group", "zone"]).avgR_centred_within_setup; nd_ = M[~M.primary & M.t.notna()]
w("## Plain-English reading\n")
w(f"1. **Does the entry's place against yesterday's high and low separate our winners from our losers? {npass} of the {fam} primary Live slopes pass.** Room ahead: USES {f(pr_[('room', 'USES')].slope)} R per sd (Day t {f(pr_[('room', 'USES')].t, 2)}, Holm p {g(pr_[('room', 'USES')].p_holm4)}), NOT {f(pr_[('room', 'NOT')].slope)} (Day t {f(pr_[('room', 'NOT')].t, 2)}, Holm p {g(pr_[('room', 'NOT')].p_holm4)}). "
  f"Position in yesterday's range, turned to the trade's side: USES {f(pr_[('pos_side', 'USES')].slope)} (Day t {f(pr_[('pos_side', 'USES')].t, 2)}), NOT {f(pr_[('pos_side', 'NOT')].slope)} (Day t {f(pr_[('pos_side', 'NOT')].t, 2)}). {sum(1 for r in pr_.values() if r.lo < 0 < r.hi)} of the four 95% ranges include zero; largest |t|: raw trades {g(max(abs(r.t) for r in pr_.values()))}, one trade per bet {g(PC[PC.check.str.startswith('one trade')].t.abs().max())}, against same-side trades of the same 5-minute bar {g(PC[PC.check.str.startswith('same 5-min')].t.abs().max())}.")
w(f"2. **Size of the test.** NOT has {n_(pr_[('room', 'NOT')].n)} trades in {int(pr_[('room', 'NOT')].days)} sessions and could have seen a slope of about {g(pr_[('room', 'NOT')].mde80, 3)} R per sd (80% power, before Holm); USES {n_(pr_[('room', 'USES')].n)} trades in {int(pr_[('room', 'USES')].days)} sessions, about {g(pr_[('room', 'USES')].mde80, 3)}. "
  f"Without the best day / top 2 days the NOT room slope is {f(pr_[('room', 'NOT')].slope_wo_best)} / {f(pr_[('room', 'NOT')].slope_wo_top2)} (full sample {f(pr_[('room', 'NOT')].slope)}).")
w(f"3. **Zones of yesterday's range (described).** After taking out each setup's own average, Live NOT trades entered beyond the level ahead average {f(zc[('NOT', 2)])} R against the setup's norm, near half {f(zc[('NOT', 1)])}, far half {f(zc[('NOT', -1)])}, beyond the level behind {f(zc[('NOT', -2)])}: the largest of the four is {g(max(abs(zc[('NOT', z)]) for z in (2, 1, -1, -2)), 3)} R from zero.")
w(f"4. **Setups that use a prior-day level, as a group (context):** Live avg R after costs USES {f(LU.loc['USES'].avgR)} ({n_(LU.loc['USES'].trades)} trades, Day t {f(LU.loc['USES'].day_t, 2)}, w/o best day {f(LU.loc['USES'].avgR_wo_best_day)}, w/o top 2 days {f(LU.loc['USES'].avgR_wo_top2_days)}) against NOT {f(LU.loc['NOT'].avgR)} ({n_(LU.loc['NOT'].trades)} trades, Day t {f(LU.loc['NOT'].day_t, 2)}, w/o best day {f(LU.loc['NOT'].avgR_wo_best_day)}, w/o top 2 days {f(LU.loc['NOT'].avgR_wo_top2_days)}). The CWT14 failed-break family is {pc(float(cl['trades_FAILBRK_PD']) / float(cl['trades_USES']))} of USES' Live trades. Context only, not a test of the reading.")
w(f"5. **Round-number distance (described, no verdict) leans negative outside USES:** further from a round price (in daily ATRs) went with lower R in Live NOT ({f(rn[('Live', 'NOT')].slope)} R per sd, Day t {f(rn[('Live', 'NOT')].t, 2)}, w/o top 2 days {f(rn[('Live', 'NOT')].slope_wo_top2)}; thirds {f(rn[('Live', 'NOT')].R_low)} / {f(rn[('Live', 'NOT')].R_mid)} / {f(rn[('Live', 'NOT')].R_high)}) and in the Graveyard (NOT {f(rn[('Live Graveyard', 'NOT')].slope)}, Day t {f(rn[('Live Graveyard', 'NOT')].t, 2)}; USES {f(rn[('Live Graveyard', 'USES')].slope)}, Day t {f(rn[('Live Graveyard', 'USES')].t, 2)}), but not in Live USES ({f(rn[('Live', 'USES')].slope)}, Day t {f(rn[('Live', 'USES')].t, 2)}). "
  "**Read with care:** the reading divides a cents distance by the daily ATR, so it can be high simply because a name's ATR is small in dollars (cheap or quiet names), and such names may also pay more cost per R (not measured here). Nothing here separates \"far from a round price\" from \"small-ATR name\"; no control for that was planned and none was added. It is a described row outside the Holm family, no setup reads this column, and it is not a filter proposal (rule 26). It is a candidate for a planned check in a later run (with the price / ATR level held fixed).")
gy_ = [m("Live Graveyard", x, grp) for x in ("room", "pos_side") for grp in ("USES", "NOT")]
w(f"6. **Live Graveyard (separate, described):** largest |t| of the two primary readings there {g(max(abs(r.t) for r in gy_))} (room NOT {f(m('Live Graveyard', 'room', 'NOT').slope)}, Day t {f(m('Live Graveyard', 'room', 'NOT').t, 2)}; pos_side NOT {f(m('Live Graveyard', 'pos_side', 'NOT').slope)}, Day t {f(m('Live Graveyard', 'pos_side', 'NOT').t, 2)}; USES {f(m('Live Graveyard', 'room', 'USES').slope)} and {f(m('Live Graveyard', 'pos_side', 'USES').slope)}).")
w("7. **For the verdict:** " + ("T3 Live adds no support for the prior-day-level readings in our setups. " if npass == 0 else f"{npass} primary Live slope(s) pass; see the table. ") + "By the plan T3 is printed next to the verdict and never raises it.\n")
w("## Rule changes inside the window (read these with every figure)\n")
ar = RC[RC.arena_1202]; pr = RC[RC.pd_related]
w(f"{len(RC)} ledger entries took effect {RC.effective.min()}..{RC.effective.max()} (`t3_live_rule_changes.csv`, from `research/ledger.jsonl`): " + ", ".join(f"{k} {v}" for k, v in RC.effective.str[:7].value_counts().sort_index().items()) + ". "
  f"The largest is **ARENA, 2026-12-02** ({len(ar)} entries: one rulebook in every non-Graveyard account, 1R = 0.125% of equity, -2R per-setup daily stop, cost filter, SHOCK-V, TOP30 priority, account map). Every Live figure below mixes sessions before and after it; the split \"before / from 12-02\" is printed and cannot credit one of those changes. "
  f"{len(pr)} entries name a prior-day-level setup (moves to / from the Graveyard, scale-out, the R2A exception, Workbench copies):\n")
w(tab([[r.effective, r.ledger_id, str(r.what)[:170]] for r in pr.itertuples()], ["effective", "ledger id", "what"]))
w("## Who uses a prior-day level (list written and committed before any R was loaded)\n")
gq = RL.groupby(["group", "subgroup"], dropna=False).agg(setups=("setup", "size"), trades=("live_trades", "sum")).reset_index()
w(tab([[r.group, r.subgroup if isinstance(r.subgroup, str) else "", r.setups, n_(r.trades)] for r in gq.itertuples()], ["group", "kind", "setups with closed Live trades", "closed trades, all accounts incl. Graveyard (count known before R)"]))
w("USES = an entry condition that really runs reads the stock's own prior-day high / low: FAILBRK_PD = CWT14 failed break of yesterday's high / low (incl. the two R2A legs and one Workbench copy), PD_DIST = a Setup Generator condition on `dist_pdh_atr` / `dist_pdl_atr`, "
  "ST_PD = ST1 (inside yesterday's range) and ST5 (cross above yesterday's high), SWEEP_PD = LIQ sweep of yesterday's low. **No setup with Live trades has a `dist_round_atr` condition.** "
  "NOT / PD_RANGE = conditions on the SIZE of yesterday's range (`day_vs_prev_range`), not on where the price sits against a level. Prior-close readings (gap) are NOT. Each module was opened; rules per setup in `t3_live_rules.csv`.\n")
w("## Coverage (blind step, before R)\n")
dr = [i for i in E.index if i.startswith("dropped: ")]
w(tab([[i.replace("dropped: ", "dropped: "), n_(el[i]), n_(eg[i])] for i in ["trades", "sessions", "symbols", "symbol_days", "trades_on_the_200_names"] + dr + ["no_dist_pdh_atr", "no_pd_pos", "reading_bar_had_no_trade"]] +
      [["share of trades already beyond the level ahead", pc(el["beyond_the_level_ahead"]), pc(eg["beyond_the_level_ahead"])], ["share of trades outside yesterday's range", pc(el["outside_yesterdays_range"]), pc(eg["outside_yesterdays_range"])], ["long share", pc(el["long_share"]), pc(eg["long_share"])]], ["", "Live", "Live Graveyard"]))
ic = re.findall(r"input check (prior-day \w+), .*?\((\d+) symbol-days.*?median \|diff\| ([\d.]+), 90% ([\d.]+), 99% ([\d.]+), max ([\d.]+), share above 0.02 ATR ([\d.]+), share above 0.10 ATR ([\d.]+), daily wider ([\d.]+)", LOG)
fq = [int(x) for x in re.findall(r"requests so far (\d+)", FLOG)]; fs = re.search(r"^(\d+) symbol-days outside the (\d+) names on disk; (\d+) symbols, (\d+) sessions", FLOG, re.M)
w(f"Fetched for this part (Alpaca GET, 2026 dates only, after the main download was DONE): 1-min SIP bars for {n_(fs.group(1))} traded symbol-days of {n_(fs.group(3))} symbols outside the 200 names, and daily bars 2026-08-20..2026-12-31 (split-adjusted and raw) for every traded symbol; {n_(max(fq))} requests, one at a time. "
  + (" ".join(f"Input check, {a}: the daily bar against the prior session's RTH 1-min bars (Hunch's form, used in T1 / T2 / T4) on {n_(b)} symbol-days of the 200 names: median difference {c} ATR, 99% {e_} ATR, more than 0.02 ATR apart on {100 * float(s2):.2f}%, more than 0.10 ATR on {100 * float(s10):.2f}%; the daily bar is the wider one on {100 * float(wd):.2f}%." for a, b, c, d, e_, mx, s2, s10, wd in ic)) + "\n")
fd = re.search(r"all PD_DIST conditions: (\d+) of (\d+) trade-conditions true", LOG); fb = re.findall(r"(CWT14-failbrk-pd[lh])\* .*?: trades (\d+), share > 0 ([\d.]+), median ([+\-\d.]+)", LOG)
w(f"Blind fidelity check (inputs only, `t3_entry_check.py`): the readings rebuilt here satisfy the Setup Generator setups' own `dist_pdh_atr` / `dist_pdl_atr` condition on {n_(fd.group(1))} of {n_(fd.group(2))} trade-conditions; " + "; ".join(f"{a}: the close is back inside the level on {100 * float(c):.1f}% of {n_(b)} trades (median {d} ATR from it)" for a, b, c, d in fb) + ". So the anchoring (daily-bar levels, 5-minute close at the signal) matches what the live code read.\n")
w("## Mean R of the two groups (context, not a test of the reading)\n")
def grow(r): return [r.source, r.group, r.cut, n_(r.trades), int(r.sessions), int(r.setups), f(r.avgR), f(r.totalR, 1), f(r.day_t, 2), f(r.avgR_wo_best_day), f(r.avgR_wo_top2_days), ("n/a (total <= 0)" if pd.isna(r.best_day_share_of_totalR) else "over 100% (total R near zero)" if r.best_day_share_of_totalR > 1 else pc(r.best_day_share_of_totalR))]
gh = ["source", "group", "cut", "trades", "sessions", "setups", "avg R", "total R", "Day t", "avg R w/o best day", "avg R w/o top 2 days", "best day's share of total R"]
w(tab([grow(r) for r in GR[GR.source == "Live"].itertuples()], gh))
w("## Primary: 4 Live slopes (R after LR8 costs per one within-setup sd of the reading; day-clustered)\n")
w(f"**{npass} of the {fam} primary Live slopes pass**" + (" (USES is too thin by the plan's rule: under 500 trades or 15 sessions, so the family is the 2 NOT tests)" if thin else " (USES clears the plan's size bar of 500 trades and 15 sessions: Holm over 4)") + ". \"Passes\" = Holm p < 0.05 on raw trades AND one-trade-per-bet t of at least 2 with the same sign.\n")
rows = []
for x in ("room", "pos_side"):
    for grp in ("USES", "NOT"):
        r = m("Live", x, grp); a = chk(x, grp, "one trade per bet"); b = chk(x, grp, "same 5-min bar")
        rows.append([x, grp, n_(r.n), int(r.days), int(r.setups), f(r.get("slope")), f"{f(r.get('lo'))} to {f(r.get('hi'))}", f(r.get("t"), 2), g(r.get("p"), 3), g(r.get("p_holm4"), 3), f(r.get("t_day_and_ticker"), 2), f(r.get("slope_wo_best")), f(r.get("slope_wo_top2")), share(r),
                     f"{f(r.get('R_low'))} / {f(r.get('R_mid'))} / {f(r.get('R_high'))}", f"{f(r.get('high_minus_low'))} ({f(r.get('hl_lo'))} to {f(r.get('hl_hi'))})", f"{f(a.get('slope'))} (t {f(a.get('t'), 2)})", f"{f(b.get('slope'))} (t {f(b.get('t'), 2)})", g(r.get("mde80"), 3), r.wording])
w(tab(rows, ["reading", "group", "trades", "days", "setups (20+)", "slope", "95% CI", "Day t", "p", "Holm p", "t (day and ticker)", "slope w/o best day", "slope w/o top 2 days", "best day's share", "avg R by third (low / mid / high)", "best minus worst third (95% CI)", "one trade per bet", "same side and 5-min bar control", "smallest slope seen at 80% power", "wording"]))
w("`room` = " + NM["room"] + "; + = the level ahead of the trade has not been reached. `pos_side` = " + NM["pos_side"] + "; + = the entry sits in the half of yesterday's range the trade points to. The two are close to mirror images (room falls as pos_side rises), so they are not two independent findings; Holm counts them as two. "
  "A USES setup already cuts on the level, so inside it the reading has a narrow range: its slope says whether more or less room did better INSIDE the rule, it does not judge the rule.\n")
du = DF[DF.source == "Live"].set_index("reading")
w("USES minus NOT slope (Live, day-clustered jointly, not a test): " + "; ".join(f"{x} {f(du.loc[x].uses_minus_not)} (t {f(du.loc[x].t, 2)})" for x in du.index) + ".\n")
w("### Splits of the primary slopes (described, not tests)\n")
rows = []
for x in ("room", "pos_side"):
    for grp in ("USES", "NOT"):
        o = [x, grp]
        for k in ("era: before 12-02", "era: from 12-02", "to 12-24 only", "side: long", "side: short"):
            r = sp("Live", x, grp, k); o.append("n/a" if r is None or pd.isna(r.get("slope")) else f"{f(r.slope)} (t {f(r.t, 2)}, {n_(r.n)} tr, {int(r.days)} d)")
        rows.append(o)
w(tab(rows, ["reading", "group", "before ARENA 12-02", "from 12-02", "to 12-24 only", "longs", "shorts"]))
w("## Described (no verdict)\n")
rows = []
for src in ("Live", "Live Graveyard"):
    for grp in ("USES", "NOT"):
        r = m(src, "dist_round_atr", grp); rows.append([src, grp, n_(r.n), int(r.days), int(r.setups), f(r.get("slope")), f"{f(r.get('lo'))} to {f(r.get('hi'))}", f(r.get("t"), 2), f(r.get("slope_wo_best")), f(r.get("slope_wo_top2")), f"{f(r.get('R_low'))} / {f(r.get('R_mid'))} / {f(r.get('R_high'))}", f"{f(r.get('high_minus_low'))} ({f(r.get('hl_lo'))} to {f(r.get('hl_hi'))})"])
w("**Distance to the round price / daily ATR (unsigned; higher = further from a round price):**\n"); w(tab(rows, ["source", "group", "trades", "days", "setups (20+)", "slope", "95% CI", "Day t", "w/o best day", "w/o top 2 days", "avg R by third (low / mid / high)", "best minus worst third (95% CI)"]))
w("**Mean R per zone of yesterday's range, turned to the trade's side** (setups with 20+ usable trades; \"centred\" = R minus the setup's own mean, so a zone is not credited with the setups that happen to trade there):\n")
w(tab([[r.source, r.group, r.zone_name, n_(r.trades), pc(r.share_of_trades), int(r.sessions), int(r.setups), f(r.avgR), f(r.avgR_centred_within_setup), f(r.day_t_centred, 2), f(r.avgR_wo_best_day), f(r.avgR_wo_top2_days)] for r in ZO.itertuples()],
      ["source", "group", "zone", "trades", "share", "sessions", "setups", "avg R", "avg R centred within setup", "Day t (centred)", "avg R w/o best day", "avg R w/o top 2 days"]))
w("## Live Graveyard (separate, never pooled; described)\n")
rows = []
for x in ("room", "pos_side"):
    for grp in ("USES", "NOT"):
        r = m("Live Graveyard", x, grp); rows.append([x, grp, n_(r.n), int(r.days), int(r.setups), f(r.get("slope")), f"{f(r.get('lo'))} to {f(r.get('hi'))}", f(r.get("t"), 2), g(r.get("p"), 3), f(r.get("slope_wo_best")), f(r.get("slope_wo_top2")), f"{f(r.get('R_low'))} / {f(r.get('R_mid'))} / {f(r.get('R_high'))}", f"{f(r.get('high_minus_low'))} ({f(r.get('hl_lo'))} to {f(r.get('hl_hi'))})"])
w(tab(rows, ["reading", "group", "trades", "days", "setups (20+)", "slope", "95% CI", "Day t", "p (unadjusted)", "w/o best day", "w/o top 2 days", "avg R by third (low / mid / high)", "best minus worst third (95% CI)"]))
w(tab([grow(r) for r in GR[(GR.source == "Live Graveyard") & GR.cut.isin(["all", "before 12-02", "from 12-02"])].itertuples()], gh))
w("## USES setups one by one (Live, 20+ trades; context only, no per-setup proposal)\n")
q = PS[(PS.source == "Live") & (PS.trades >= 20)].sort_values("trades", ascending=False)
w(tab([[r.setup, r.subgroup, r.side, n_(r.trades), int(r.sessions), f(r.avgR), f(r.totalR, 1), f(r.day_t, 2), f(r.avgR_wo_best_day), f(r.avgR_wo_top2_days), f(r.median_room, 2), f(r.median_pos_side, 2)] for r in q.itertuples()], ["setup", "kind", "side", "trades", "sessions", "avg R", "total R", "Day t", "avg R w/o best day", "avg R w/o top 2 days", "median room (ATR)", "median pos_side"]))
nd = M[~M.primary & M.t.notna()]
w("## Counts and limits\n")
w(f"- **Configurations (this part): {len(M) + ZO.groupby(['source', 'group']).ngroups} planned** = {len(M)} slopes (3 readings x USES / NOT x Live, Live Graveyard) + {ZO.groupby(['source', 'group']).ngroups} zone tables (`pd_zone` x USES / NOT x Live, Live Graveyard): the Live and Graveyard two-thirds of PREREG's 24 for T3. "
  f"Companion rows of the 4 primaries, planned as in I14: {len(PC)} (one trade per bet, same side-and-5-min-bar control). **[added]: 0.** Splits (era, side, to 12-24), thirds, USES minus NOT and the mean-R context tables are not configurations.")
w(f"- Of the {len(nd)} non-primary slope rows with a slope, {int((nd.t.abs() >= 2).sum())} reach |t| 2 unadjusted; about {max(1, round(len(nd) * .05))} would be expected by chance.")
w("- One anchoring only (PREREG): daily-bar levels and ATR, 5-minute close. The live code sees the 5-minute frame a few seconds after the bar closes; the prior-day levels and the ATR here are from today's pull of the daily bars (split-adjusted; symbol-days changed by a later split dropped, counted above), not from the live morning's pull.")
w("- Live window: 61 sessions at most, many setups and account rules changed inside it (table above). A slope here is an association inside our own trades, after each setup's entry rule has already selected them.")
w("- Within-setup scaling: one sd of `room` is a different number of ATRs in each setup; thirds are cut within setup.")
w("\nFiles: `t3_live_main.csv` (all slopes), `t3_live_primary_checks.csv`, `t3_live_thirds.csv`, `t3_live_splits.csv`, `t3_live_zones.csv`, `t3_live_groups.csv`, `t3_live_per_setup.csv`, `t3_live_uses_minus_not.csv`, `t3_live_coverage.csv`, `t3_live_entry_coverage.csv`, `t3_live_entry_log.txt`, `t3_live_fetch_log.txt`, `t3_live_rules.csv`, `t3_live_rule_changes.csv`. Code: `../code/t3_live_rules.py`, `fetch_live.py`, `t3_entry.py`, `t3_live.py`, `t3_rule_changes.py`, `t3_live_report.py`.\n")
(RES / "T3_live.md").write_text("\n".join(L)); print("written", RES / "T3_live.md", len("\n".join(L)), "chars")
