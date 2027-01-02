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
  + (" ".join(f"Input check, {a}: the daily bar against the prior session's RTH 1-min bars (Hunch's form, used in T1 / T2 / T4) on {n_(b)} symbol-days of the 200 names: median difference {c} ATR, 99% {e_} ATR, more than 0.02 ATR apart on {pc(float(s2))}, more than 0.10 ATR on {pc(float(s10))}; the daily bar is the wider one on {pc(float(wd))}." for a, b, c, d, e_, mx, s2, s10, wd in ic)) + "\n")
w("## Mean R of the two groups (context, not a test of the reading)\n")
def grow(r): return [r.source, r.group, r.cut, n_(r.trades), int(r.sessions), int(r.setups), f(r.avgR), f(r.totalR, 1), f(r.day_t, 2), f(r.avgR_wo_best_day), f(r.avgR_wo_top2_days), pc(r.best_day_share_of_totalR) if not pd.isna(r.best_day_share_of_totalR) else "n/a (total <= 0)"]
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
