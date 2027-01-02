"""WK-01: render kq12/out/table.csv -> kq12/TABLE.md and the owner card draft (chart from the same numbers).
    python render.py <research/week_review_1231>          Educational only - not financial advice."""
import json, sys
from pathlib import Path
import pandas as pd

W = Path(sys.argv[1]); O = W / "kq12/out"
R = pd.read_csv(O / "table.csv"); P = pd.read_csv(O / "rw7_sessions.csv"); par = json.load(open(O / "parity.json"))


def f(v, nd=3, sign=True):
    if v is None or pd.isna(v):
        return "n/a"
    s = f"{v:+.{nd}f}" if sign else f"{v:.{nd}f}"
    return s.replace("-", "−")


def share(v):
    return "n/a" if pd.isna(v) else f"{100 * v:.0f}%"


def need(v, days):
    return "n/a" if pd.isna(v) else (f"{int(v):,}" if v <= 1000 else "> 1,000") + f" / {int(days)}"


def short(s):
    return s if len(s) <= 46 else s[:43] + "…"


L = ["Educational only — not financial advice", "",
     "# KQ-12 table — review names, raw and market-adjusted (WK-01, built 2027-01-02)", "",
     "Report only: fixed columns, no gate, no threshold tuned, nothing applied. 1 configuration (the corrected 12-27",
     "`mcf/analytics/madj.py` settings, unchanged); nothing else tried.", "",
     f"**Source.** Every figure is **Live** (journal run 1, closed lots, all 10 accounts incl. the Graveyard, identical signals",
     f"counted once), R after costs on the LR8 basis, whole record {par['first']}..{par['last']} ({par['sessions']} sessions,",
     f"{par['lots_counted_once']:,} lots; state-branch heads 2027-01-01 21:23 UTC). Market-adjusted R = R − side × beta × SPY move over",
     "the lot's own holding window × entry / |entry − stop| (beta per symbol from prior sessions only, shrunk to the",
     f"ETF-leverage prior); coverage {100 * par['adj_cover_all']:.0f}% of lots ({par['exit_after_pack']} lots in the whole panel exit after their",
     "session's SPY bars end). It is a measurement, not a hedge or a rule. Locked block not read.",
     f"Parity: Testing A–H since 12-02 {f(par['AH_R_since_1202'], 1)}R / {par['AH_lots']:,} lots, week 12-28 {f(par['AH_week_1228'], 1)}R (= REVIEW.md, GW8).", "",
     "**Rules in effect inside the window:** LR8 costs (11-12), Epoch 1 (11-19), BRAKE-BURST (11-23), AV50 / ETF-STOP50",
     "(11-30), ARENA-U2 (12-02: −2R per-setup stop, −20R halt, 0.15R cost filter, 1R = 0.125%), HALT-SCALE (12-03), Friday",
     "reviews 12-04 / 12-11 / 12-18, ROT-B8 / ACCEL-K12 / GY-MOVE-1228 (12-28), GEN-EXTRA (12-29 / 12-30), EXT-SL-1229 (12-30).",
     "No review since 12-18.", "",
     "**Columns.** Avg = R per lot; w/o best / w/o top 2 = avg with the best 1 / 2 sessions left out; best share = best",
     "session ÷ total (n/a when total ≤ 0); Day t = t of the per-session mean; Shrunk = n/(n+150)·avg + 150/(n+150)·(−0.10)",
     "(C3-BAR2); Last 10 = total R of the last 10 traded sessions; Needed / have = sessions needed to tell the record's own",
     "per-day mean from zero (80% power, two-sided 5%, `sessions_needed`) / traded sessions it has. Lists from",
     "`../wk01/footrace.json` (regenerated through 12-31, identical to the nightly file); WATCH = the other names in GW8's",
     "rule check (heavy red-day drag or forward-book contributors) — none of them is due under any rule.", ""]
for tag, col in (("Raw R (Live, LR8)", "raw_"), ("Market-adjusted R (Live, LR8, SPY move taken out)", "adj_")):
    L += [f"## {tag}", "",
          "| Setup | List | Acct | Lots / days | Total R | Avg | W/o best | W/o top 2 | Best share | Day t | Shrunk | Last 10 | Needed / have |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for _, r in R.iterrows():
        g = lambda k: r[col + k]
        L.append(f"| {short(r.setup)} | {r.list} | {r.acct} | {int(g('n')):,} / {int(g('days'))} | {f(g('total'), 1)} | {f(g('avg'))} | {f(g('wo1'))} | "
                 f"{f(g('wo2'))} | {share(g('best_share'))} | {f(g('t'), 2)} | {f(g('shrunk150'))} | {f(g('last10'), 1)} | {need(g('need'), g('days'))} |")
    L.append("")
ex = R[R.list.str.contains("EXIT|RETIRE|GY-LIFE")]
flip = R[(R.raw_avg <= 0) != (R.adj_avg <= 0)]
L += ["## What the adjusted column changes (read, not a rule)", "",
      f"- Of the {len(ex)} names on a review list, **{int((ex.adj_avg < 0).sum())} of {len(ex)} stay negative** on market-adjusted avg R and "
      f"{int((ex.adj_wo1 < 0).sum())} of {len(ex)} without their best day. No listed exit is a market artefact.",
      f"- RW7-gapdn-bounce-early-short-FD gets **worse** with the market taken out: avg {f(R.raw_avg[R.setup == 'RW7-gapdn-bounce-early-short-FD'].iloc[0])} → "
      f"{f(R.adj_avg[R.setup == 'RW7-gapdn-bounce-early-short-FD'].iloc[0])}, day t {f(R.raw_t[R.setup == 'RW7-gapdn-bounce-early-short-FD'].iloc[0], 2)} → "
      f"{f(R.adj_t[R.setup == 'RW7-gapdn-bounce-early-short-FD'].iloc[0], 2)}: its green days were down-tape days.",
      f"- Sign changes raw → adjusted ({len(flip)}, all on the WATCH list, none due): " + "; ".join(f"{short(s)} {f(a)} → {f(b)}" for s, a, b in zip(flip.setup, flip.raw_avg, flip.adj_avg)) + ".",
      "  On this measure the positive raw records of the short generator names lean on the tape; it is a reading over 7–17 days, not a verdict, and they keep getting reps under the existing rules.",
      "- WATCH rows with 2–3 traded days have no usable t or sessions-needed figure (below reps; no verdict, rule 26).", "",
      "## RW7-gapdn-bounce-early-short-FD (Testing F) per session since ARENA", "",
      "| Session | Lots | Raw R | Market-adjusted R | SPY over its holds (avg %) | Note |", "|---|---|---|---|---|---|"]
note = {"2026-12-11": "owner tap 'Keep it' (provisional), condition: needs green 12-14 and 12-15", "2026-12-14": "condition day 1: green",
        "2026-12-15": "condition day 2: green → 2 of 3, keep 5 more", "2026-12-16": "5-session window starts (bar: 3 of 5 green)",
        "2026-12-22": "window ends: 0 of 5 green", "2026-12-31": "6 sessions after the window: 0 green"}
for _, r in P.iterrows():
    L.append(f"| {r.date[5:]} | {int(r.lots)} | {f(r.raw_R, 1)} | {f(r.adj_R, 1)} | {f(r.spy_pct, 2)} | {note.get(r.date, '')} |")
a = P[P.date >= "2026-12-16"]; w2 = a[a.date <= "2026-12-22"]; w3 = a[a.date > "2026-12-22"]; c = P[P.date.isin(["2026-12-14", "2026-12-15"])]
L += ["", f"- Condition days 12-14 / 12-15: raw {f(c.raw_R.sum(), 1)}R, market-adjusted {f(c.adj_R.sum(), 1)}R (SPY fell during its holds on both days).",
      f"- 12-16..12-22 (the 5 more sessions): raw {f(w2.raw_R.sum(), 1)}R, {int((w2.raw_R > 0).sum())} of 5 green; adjusted {f(w2.adj_R.sum(), 1)}R.",
      f"- 12-23..12-31 (6 sessions): raw {f(w3.raw_R.sum(), 1)}R, {int((w3.raw_R > 0).sum())} green; adjusted {f(w3.adj_R.sum(), 1)}R.",
      f"- All 11 sessions after the condition was met: raw **{f(a.raw_R.sum(), 1)}R**, market-adjusted {f(a.adj_R.sum(), 1)}R on {int(a.lots.sum())} lots",
      "  (REVIEW.md / GW8 show −95.7R and −32.6R: sums of rounded days, same lots).", "",
      "Files: `kq12.py` (builder), `render.py`, `out/table.csv`, `out/rw7_sessions.csv`, `out/parity.json`.", ""]
(W / "kq12/TABLE.md").write_text("\n".join(L))

rw = R[R.setup == "RW7-gapdn-bounce-early-short-FD"].iloc[0]
C = P[P.date >= "2026-12-11"]
card = {
 "id": "WK-01",
 "title": "Overdue weekly review (holiday Fridays 12-25 and 01-01) and RW7: run it now on data through 12-31, and does RW7 go to the Graveyard?",
 "question": "Two picks on one card. (1) FRIDAY-DATE: run the holiday-week review now on data through 12-31 (effective Monday 01-04), or wait for Friday 01-08? (2) RW7-REEVAL: move RW7-gapdn-bounce-early-short-FD (Testing F) to the Graveyard, or keep it? Each pick can carry a comment or condition.",
 "recommendation": f"Run the review now and move RW7 to the Graveyard: it is {f(rw.raw_total, 1)}R on {int(rw.raw_n):,} Live lots (day t {f(rw.raw_t, 2)}), worse with the market taken out (avg {f(rw.adj_avg)} vs {f(rw.raw_avg)}, day t {f(rw.adj_t, 2)}), and it lost {abs(a.raw_R.sum()):.1f}R in the 11 sessions after your 12-11 condition was met.",
 "options": [
  {"code": "WK-01 run+GY", "label": "Run the review now (effective Mon 01-04), RW7 to the Graveyard"},
  {"code": "WK-01 run+keep", "label": "Run the review now, keep RW7 in Testing F"},
  {"code": "WK-01 wait", "label": "Wait for Friday 01-08 (everything plays as it is next week)"},
  {"code": "WK-01 wait+GY", "label": "Wait for 01-08 for the rest, but move RW7 to the Graveyard now"}],
 "comment_allowed": True,
 "chart": {"type": "bar", "title": "RW7 (Testing F) R per session since the 12-11 'Keep it' tap — Live, LR8 costs in",
           "x_label": "session", "y_label": "R", "labels": [d[5:] for d in C.date],
           "series": [{"name": "Raw R", "data": [round(float(v), 1) for v in C.raw_R]},
                      {"name": "Market-adjusted R", "data": [round(float(v), 1) for v in C.adj_R]}],
           "annotations": [{"at": "12-15", "text": "condition met (12-14, 12-15 green)"}, {"at": "12-22", "text": "next 5 sessions: 0 of 5 green"}]},
 "numbers": [
  f"RW7 whole Live record: {int(rw.raw_n):,} lots / {int(rw.raw_days)} days, {f(rw.raw_total, 1)}R, avg {f(rw.raw_avg)}, w/o best day {f(rw.raw_wo1)}, w/o top 2 {f(rw.raw_wo2)}, day t {f(rw.raw_t, 2)}, shrunk {f(rw.raw_shrunk150)}, last 10 sessions {f(rw.raw_last10, 1)}R; best-day share n/a (total below 0)",
  f"RW7 market-adjusted: avg {f(rw.adj_avg)}, w/o best day {f(rw.adj_wo1)}, w/o top 2 {f(rw.adj_wo2)}, day t {f(rw.adj_t, 2)}",
  f"12-11 condition: 12-14 {f(c.raw_R.iloc[0], 1)}R and 12-15 {f(c.raw_R.iloc[1], 1)}R were green (adjusted {f(c.adj_R.iloc[0], 1)} / {f(c.adj_R.iloc[1], 1)}); next 5 sessions 0 of 5 green ({f(w2.raw_R.sum(), 1)}R); 6 sessions since 0 green ({f(w3.raw_R.sum(), 1)}R); 11 sessions {f(a.raw_R.sum(), 1)}R raw, {f(a.adj_R.sum(), 1)}R adjusted",
  "Review lists on data through 12-31: FOOTRACE-EXIT 4 (RW7-FD in F, ST7-rsi50dn-long-pm-t1s1-FD-WB1 in G, CWT14-failbrk-orl-p10-long-WB5 in D, GEN-261125-09 in Gen), RETIRE-R3 7 (all Graveyard), GY-LIFE archive 1 (GEN-261029-03)",
  f"Market-adjusted check: {int((ex.adj_avg < 0).sum())} of {len(ex)} listed names stay negative with the market taken out",
  "Rule changes inside the record: ARENA-U2 from 12-02 (−2R per-setup stop, 0.15R cost filter, 1R = 0.125%), HALT-SCALE 12-03, ROT-B8 / ACCEL-K12 12-28, EXT-SL-1229 12-30",
  "Honest size: RW7 alone is about −2.7R per session since 12-03 (not a promise); GW8 SIMULATED removal from 12-21 turns 2 near-flat days green and leaves 12-31 deep red"],
 "if_yes": "After-hours PR (not applied now): listed moves as the rules say, RW7 switched off in Testing F in the same change as its Graveyard move, ledger entries, assignments.json regenerated, then a seat audit for the freed seats (F, G, D, Gen). The GEN names leave only with your consent (rule 20).",
 "evidence_files": ["research/week_review_1231/kq12/TABLE.md", "research/week_review_1231/kq12/out/table.csv", "research/week_review_1231/kq12/out/rw7_sessions.csv",
                    "research/week_review_1231/wk01/footrace.json", "research/week_review_1231/wk01/arena_reps.json",
                    "research/bdi/greenweek_0102/reddrag/NOTES.md", "research/week_review_1231/REVIEW.md"],
 "conflict_note": "Two earlier statements may conflict with a yes, so this is asked first. (a) The weekly review (FOOTRACE-EXIT, RETIRE-R3, GY-LIFE) is a Friday-after-close item (owner 2026-11-19 / 11-20); 12-25 and 01-01 were holidays, so a run this weekend on data through 12-31 is off the Friday window. (b) Moving RW7 replaces your provisional 12-11 'Keep it' tap, whose condition was 'needs green 12-14 and 12-15': both were green, the follow-on bar (3 of the next 5 green) was missed 0 of 5, and whether a miss means 'move' or 'ask again' is your call. This is a rule-based review item, not a losing-day ask (owner 2026-11-23). Replaces the open FRIDAY-DATE and RW7-REEVAL cards. Nothing is applied without your answer; with no answer before Monday 08:35 ET every listed setup plays as it is.",
 "source": "Live (journal run 1, all accounts, identical signals once), LR8 R after costs, through 2026-12-31. Market-adjusted R per mcf/analytics/madj.py: a measurement, not a rule.",
 "disclaimer": "Educational only — not financial advice"}
(W / "cards/WK-01-friday-date-rw7.json").write_text(json.dumps(card, indent=1, ensure_ascii=False) + "\n")
print("ok", len(R), "rows;", len(flip), "sign flips")
