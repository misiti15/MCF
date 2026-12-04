"""Writes REPORT.md from results.json (INDEX 1204). Educational only - not financial advice."""
import json
import sys
from pathlib import Path

OUT = Path(sys.argv[1])
d = json.loads((OUT / "results.json").read_text())
V = {v["name"]: v for v in d["variants"]}


def pct(m, k):
    return (m.get(k) or {}).get("ret_pct")


def vs(m):
    v = m.get("vs_spy_matched") or {}
    return (v.get("book") or {}).get("ret_pct"), (v.get("spy") or {}).get("ret_pct")


def row(name, r, extra=True):
    f, e = r["full"], r["ex_1125"]
    b, s = vs(f)
    be, _ = vs(e)
    cells = [name.replace("|", " / "), f["weeks"], f["trades"], f["total_r"], f["avg_r"], f.get("avg_r_wo_best_day"),
             f"{f['green_weeks']}/{f['weeks']}", f["worst_week_r"],
             r.get("turnover_per_rebalance", "-"), r.get("avg_basket", "-"),
             f"{r['short_reviews']}/{r['reviews']}" if "reviews" in r else "-",
             pct(f, "usd100k_0.5pct"), pct(f, "usd100k_1pct"), f"{b} vs {s}",
             e["total_r"], e["avg_r"], f"{e['green_weeks']}/{e['weeks']}", pct(e, "usd100k_1pct"), be]
    return "| " + " | ".join("-" if c is None else str(c) for c in cells) + " |"


HDR = ("| book | wks | trades | total R | avg R | avg R w/o best day | green wks | worst wk R | turnover / rebal | avg basket "
       "| short reviews | $100k 0.5% (%) | $100k 1% (%) | vs SPY matched risk (book % vs SPY %) | ex-11-25 R | ex-11-25 avg R "
       "| ex-11-25 green wks | ex-11-25 $100k 1% (%) | ex-11-25 vs SPY matched (book %) |\n" + "|---" * 19 + "|")
B = d["baselines"]
spy = B["spy"]
w = d["window"]
sup = d["supply"]
L = []
A = L.append
A("# INDEX 1204 — Primary as a rotating index of setups (research only)\n")
A("**Educational only — not financial advice.** Paper (live journal) results, R after costs (LR8). No config, setup, "
  "account or order change; owner \"INDEX test yes\" 2026-12-04.\n")
A("## Verdict\n")
A(f"- **No variant is positive.** {d['positive_full']} of {d['configs_tried']} configurations finished above 0R over "
  f"{w['start']}..{w['end']} ({w['weeks']} weeks, {w['sessions']} sessions); **{d['positive_ex_1125']} of "
  f"{d['configs_tried']} are positive even without 11-25** (the L3 blow-up day). Not a pass.")
A(f"- Every index book also lost to SPY at the same risk (SPY {vs(B['all']['full'])[1]}% over the matched sessions; "
  f"SPY buy-and-hold {spy['ret_pct']}% over the window = ${spy['final_usd']:,} from $100,000).")
A("- The setup supply is the binding problem: at the Monday reviews there were "
  + ", ".join(f"{s['week'][5:]}: {s['contender']} C / {s['winning']} W" for s in sup)
  + " (C = Contender, W = Winning). A Winning-only index was nearly empty (0.5-0.7 setups on average) and a "
  "Contender index of 10-15 was short at 5-6 of 7 reviews.")
A(f"- {d['configs_tried']} configurations tried (pre-registered in prereg.json: 72 equal-risk + 18 with the -2R daily "
  f"cap); they collapse to {len({(v['full']['trades'], v['full']['total_r']) for v in d['variants']})} distinct "
  "outcomes because the pools were so small (e.g. every Winning-no-fill variant with the same rebalance is identical, "
  "and Winning-fill = Contender whenever Winning had < 1-2 setups).\n")

A("## Best 3 distinct outcomes by the pre-registered order (total R) and the best filled books, with baselines\n")
A(HDR)
seen, top3 = set(), []
for n in d["ranked"]:
    k = (V[n]["full"]["trades"], V[n]["full"]["total_r"])
    if k not in seen:
        seen.add(k)
        top3.append(n)
    if len(top3) == 3:
        break
for n in top3:
    ties = sum((V[m]["full"]["trades"], V[m]["full"]["total_r"]) == (V[n]["full"]["trades"], V[n]["full"]["total_r"]) for m in V)
    A(row(n + f" (+{ties - 1} identical)" if ties > 1 else n, V[n]))
for n in ("winning_fill|N5|c20|nobuf|1w|cap2R", "contender|N5|c20|buf|1w|cap2R", "contender|N5|c20|buf|1w|eq"):
    A(row(n + " (filled)", V[n]))
for k in ("top5", "top10", "all"):
    A(row(B[k]["label"], B[k]))
A(f"\nSPY buy-and-hold (100% of the account): {spy['ret_pct']}% (max drawdown {spy['max_dd_pct']}%); without 11-25 "
  f"{spy['ret_ex_1125_pct']}% (SPY moved {spy['spy_1125_ret_pct']}% that day).\n")
A("The top three by total R are the Winning-only (no fill) books: least negative because they barely traded "
  "(152-205 trades, average basket under 1 setup), not because the structure works. Among books that actually held "
  "~3-5 setups, the best are the 5-setup C20 books with the -2R cap (about -82 to -88R; -30R without 11-25).\n")

A("## What each structure element did (paired: same config, one element changed)\n")
A("- **Buffer** (enter ≤ N/2, stay ≤ 2N): cuts turnover by about 40-45% (top 5: 4.3 → 2.3 setups changed per weekly "
  "review; top 10: 7.2 → 3.8) and fewer weeks in the red (C20 top 5: 4 green weeks vs 3). Effect on R is mixed — "
  "13 better / 17 worse of 45 pairs, median 0 — mostly because the basket runs smaller (3.4 vs 4.6 setups at N = 5). "
  "Keeps turnover low; does not fix the losses.")
A("- **Weekly vs every 2 weeks**: weekly is better with 11-25 in (24 of 36 pairs worse at 2 weeks, median -126R; the "
  "2-week books held the L3 setups through 11-25), roughly neutral without it (22 of 36 pairs slightly better at 2 "
  "weeks, median +3.7R). Weekly also had the smaller worst week.")
A("- **C20 vs avg R without best day as the rank**: C20 equal or better (exbest worse in 15 of 36 pairs, better in 5).")
A("- **Per-setup -2R daily cap**: the one element that clearly helps the total: all 18 pairs better, median +138R, "
  "worst week 18/18 better — but almost all of it is 11-25. Without 11-25 it is neutral to slightly negative for the index books (8 better / "
  "10 worse, median -4.5R), while across every live setup it still adds +283R without 11-25 (the testing accounts ran "
  "without a latch until 12-02).")
rc = d["remedy_cap2R"]
for k, lab in (("contender_N10_c20_weekly", "Contender top 10, C20, weekly"), ("every_live_setup", "every live setup")):
    x = rc[k]
    A(f"  - Remedy check per setup ({lab}): {x['changed']} of {x['setups']} setups changed — {x['improved']} improved "
      f"(+{x['improved_r']}R), {x['worse']} worse ({x['worse_r']}R); net {x['net_r']}R, net without 11-25 "
      f"{x['net_r_ex_1125']}R. Biggest: " + ", ".join(f"{s} {v:+}" for s, v in list(x["biggest"].items())[:5]) + ".")
A("  - Note: the live -2R per-setup latch already applies to live R in Primary/Testing H from 10-29 (ST-P) and in "
  "every non-Graveyard account from 12-02 (ARENA-U2). It was OFF in the testing accounts from 10-23 (ST-A) to 12-01, "
  "which is where the 11-25 L3 losses happened (Testing 1 / On Deck -391R, Testing F -261R, Live Lab -187R, Explore 1 -184R, "
  "Testing 2 -135R; Primary only -42R). So the cap adds little for lots from 12-02 on — the live rulebook now does "
  "what the cap does.\n")

A("## The 11-25 dependency\n")
day = d["day_1125"]
A(f"11-25 = {day['all_r']}R across every live setup, of which the L3 family {day['l3_family_r']}R. The Monday 11-23 "
  f"walk-forward top 5 held two L3 setups ({', '.join(s for s in day['top5_basket'] if s.startswith('L3'))}). "
  "Without 11-25 every index book is still negative (filled books best about -24 to -30R over ~700-1,000 trades; the near-empty Winning-only books -9 to -40R, avg about -0.03 to "
  "-0.04R/trade) — the picked books lose less per trade than every live setup (-0.117R) but do not turn positive. The "
  "$100k simulation at 1% risk shows small positive % for a few buffered 5-setup books without 11-25 (e.g. Contender "
  "top 5, C20, buffer, weekly: +6.2% equal risk) while their R stays negative — that is sequencing / buying-power "
  "trimming, not an edge; do not read it as a pass.\n")

A("## Setup supply the index needs\n")
mx = max(s["contender"] for s in sup)
A(f"- Contender pool at the reviews: {', '.join(str(s['contender']) for s in sup)} (now {sup[-1]['contender']}, the "
  f"highest). Winning: {', '.join(str(s['winning']) for s in sup)} (now {sup[-1]['winning']}). Primary-grade: "
  f"{', '.join(str(s['primary']) for s in sup)}.")
A("- A full 5-setup Winning-only index needs ≥ 5 Winning setups every Monday (max seen 2; 0 now) — about 3-7x today's "
  "best supply; a 10-setup one ~10. With the buffer (enter at rank ≤ N/2, i.e. top 3 of 5) the pool must hold ≥ 3 "
  "fresh qualifiers to rebuild a basket. A Contender top 10 was full only from 11-23 (12, 15 Contenders).")
A("- Even with supply, the Contender label did not predict forward R in this window (forward R of every Contender book "
  "negative, with and without 11-25). The index structure needs setups whose Contender/Winning status persists out of "
  "sample, not just more names.\n")

A("## Rule / config changes inside the window (research/ledger.jsonl, effective dates)\n")
A("- 10-23 ST-A per-setup daily stop OFF in Testing 1/2 and Gen (Graveyard keeps -2R); 10-23 LL-LATCH. 10-29 ST-P "
  "Primary per-setup -2R latch. 10-30 CF Testing cost filter (> 0.15R round trip skipped). 10-30 L3-rsi5hi / "
  "L3-fromopen promoted to Primary. 11-04 UNI1 Testing 2 top-500 pool (removed 11-12). 11-05 ROLL1 low-rep homes "
  "(Explore 1 / Live Lab). 11-11..11-13 TEAM-6 Primary (open-ended from 11-16). 11-12 LR8 live cost model, LR1 "
  "flatten, LR3 Primary halts on R after costs, account halt 300R in testing, Gen/Graveyard sizing, Testing D/E/F "
  "live, generic per-setup cap 30. 11-17 TSZ1 testing half-size lots (R comparable, $ not). 11-19 DQ-P3 one LR8 basis, "
  "C3-NS5 move. 11-23 BRAKE-BURST (≤ 30 entries per setup per 10 min), Remedy-Q L3 copies, ST7 move. 11-27 GYH / "
  "ROT-B3 moves, 11-30 ETF-STOP50. 12-02 ARENA-U2 (one rulebook: 1R = 0.125% of equity, -2R per-setup daily stop on "
  "closed R, -20R account halt, everywhere outside the Graveyard), HS-SCALE-SHOCK (SHOCK-V no-new-entries brake), "
  "ARENA-MAP (26 account moves), ARENA-RETIRE (Primary → Testing H, On Deck → Testing G), TOP30 priority.")
A("- No entry named HALT-SCALE effective 12-03 is in the ledger on claude/charming-mccarthy-i3rhhr as read today; the "
  "nearest is HS-SCALE-SHOCK effective 12-02. Results before and after 12-02 run under different risk rules; the "
  "12-02/12-03 sessions are 2 of 33.\n")

A("## Method\n")
A(f"- Data: closed live lots 10-06..12-03, every account except the Graveyard, LR8 R after costs, identical signals "
  f"once. Window starts {w['start']}, the first Monday with any setup at ≥ 20 trades and avg R w/o best day > 0; every "
  "book is scored on the same 33 sessions.")
A("- Reviews use only lots dated before the review Monday (winning_setups.setup_stats / levels; primary_candidates."
  "per_setup for C20 and avg R w/o best day). The basket trades its setups' live lots until the next review.")
A("- A picked setup that had no non-Graveyard lots that week contributes nothing (counted as idle setup-weeks in "
  "results.json; at most 10 of 55).")
A("- -2R cap: within each setup-day an entry is skipped once that setup's R closed before the entry is ≤ -2R.")
A("- $100k: primary_candidates._sim_book (risk % of start-of-day balance per trade, 4x buying power, compounding). "
  "vs SPY matched: winning_setups.vs_spy (risk per R set so the book's trailing-20-session swings match SPY's, capped "
  "at 2%).")
A("- Caveats: 7 weeks; tiny pools; paper fills; one day (11-25) dominates the totals.\n")

A("## All 90 configurations (ranked by total R)\n")
A(HDR)
for n in d["ranked"]:
    A(row(n, V[n]))
A("\nName = level | N | rank | buffer | rebalance | weighting. Files: prereg.json, index_test.py, report.py, results.json.\n")
A("Educational only — not financial advice.")
(OUT / "REPORT.md").write_text("\n".join(L) + "\n")
print("ok")
