"""KQ-16 analyst A: formatting only. Turns the CSV / JSON outputs of score.py into markdown tables.
Educational only - not financial advice.   python3 make_tables.py <run folder> <out dir>"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RUN, OUT = Path(sys.argv[1]), Path(sys.argv[2])
L = pd.read_csv(OUT / "levels.csv"); S = pd.read_csv(OUT / "summary.csv"); B = pd.read_csv(OUT / "buckets.csv")
C4 = pd.read_csv(OUT / "c4_cells.csv"); V = pd.read_csv(OUT / "verdicts.csv"); BH = pd.read_csv(OUT / "bh.csv")
T = json.loads((OUT / "tool_checks.json").read_text()); CC = pd.read_csv(RUN / "data" / "cut_counts.csv")
W1V = "before costs (Live r_gross vs What-if r_multiple)"
NOTE = ("Rule changes inside the window: FD windows 10-12; stacking / re-entry 10-13/14; twin cap and -2R per-setup limit 10-20; latch "
        "and ST-A 10-23; -2R latch in Primary 10-29; CF cost filter 10-30; LR1 / LR3 / LR8 11-12 (rows before it carry the MODELLED LR8 "
        "cost); TSZ1 11-17; C3 rules 11-19; stop rounding and FOOTRACE-EXIT 11-20; BRAKE-BURST 11-23; **ARENA one rulebook 12-02**; "
        "HALT-SCALE 12-03; Friday moves to the Graveyard 12-07 / 12-14 / 12-21. Half-days 11-27, 12-24.")


def f3(x, d=3):
    return "n/a" if x is None or (isinstance(x, float) and not np.isfinite(x)) else f"{x:+.{d}f}"


def f1(x):
    return "n/a" if x is None or not np.isfinite(x) else f"{x:+.2f}"


def pct(x):
    return "n/a" if x is None or not np.isfinite(x) else f"{100 * x:.0f}%"


def gshare(row):
    if not np.isfinite(row.wo_best) or not np.isfinite(row.value) or row.value == 0:
        return "n/a"
    return "> 100%" if row.wo_best * row.value < 0 else f"{100 * row.best_day_share:.0f}%"


def lv(n, view, level, fig):
    q = L[(L.n == n) & (L.view == view) & (L.level == level) & (L.fig == fig)]
    return q.iloc[0]


def sm(n, view, level):
    return S[(S.n == n) & (S.view == view) & (S.level == level)].iloc[0]


def bucket_table(rows, first="Bucket"):
    o = [f"| {first} | Lots | Sessions | Avg R after LR8 costs | Avg R w/o best day | Best-day share | Day-clustered t | Avg R w/o top 2 days | Avg R before costs | Avg market-adjusted R |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows.itertuples():
        bs = "n/a (total <= 0)" if not np.isfinite(r.best_day_share) else pct(r.best_day_share)
        o.append(f"| {r.bucket} | {r.lots:,} | {r.sessions} | {f3(r.avg_r)} | {f3(r.avg_wo_best_day)} | {bs} | {f1(r.day_t)} | {f3(r.avg_wo_top2)} | "
                 f"{f3(getattr(r, 'avg_r_gross', np.nan))} | {f3(getattr(r, 'avg_r_adjb', np.nan))} |")
    return o


def level_table(n, view):
    o = ["| Level | Figure | Value (R) | Jackknife t | w/o best day | Best-day share | w/o top 2 days | Day removed first |", "|---|---|---|---|---|---|---|---|"]
    names = {"G": "pooled gap G", "I": "inside part I", "W": "which-setup part W", "M": "- mix part M", "N": "- no-overlap line N",
             "F": "fixed-effects gap F", "D": "D = I - W"}
    lab = {1: "1 pooled", 2: "2 inside setup", 3: "3 inside setup x " + ("session" if CC.cut[n - 1] == "C2" else "time bucket")}
    for level in (1, 2, 3):
        for k in ("G",) if level == 1 else ("I", "W", "M", "N", "F", "D"):
            r = lv(n, view, level, k)
            o.append(f"| {lab[level]} | {names[k]} | {f3(r.value)} | {f1(r.t)} | {f3(r.wo_best)} | {gshare(r)} | {f3(r.wo_top2)} | {str(r.best_day)[5:]} |")
    return o


def kept_lines(n, view, tmin="10 lots in each bucket"):
    o = []
    for level in (2, 3):
        s = sm(n, view, level)
        o.append(f"- Level {level}: {s.groups} groups, {s.groups_overlap} with lots in both buckets ({s.lots_in_overlap:,} of {s.lots_A + s.lots_B:,} lots; "
                 f"{s.groups_A_only} A-only, {s.groups_B_only} B-only), V {s.V:.2f}, inside share I / G {f1(s.inside_share)}. Tally (groups with >= {tmin}): "
                 f"{s.tally_groups} groups, {s.tally_lots:,} lots ({pct(s.tally_lot_share)}), {s.tally_sessions} sessions; A better in {s.tally_A_better}, "
                 f"B better in {s.tally_B_better}, sign test p {s.tally_sign_p:.3f}.")
    s = sm(n, view, 2)
    if s.paired_sessions == 0:
        o.append("- Paired day t: not defined (whole-session flag: no session carries both buckets).")
    else:
        o.append(f"- Paired day t of the pooled gap (sessions carrying both buckets): mean per-session gap {f3(s.paired_mean)}R over {s.paired_sessions} sessions, t {f1(s.paired_t)}.")
    return o


def gross_table(n):
    o = ["| Level | Figure | After LR8 costs | Before costs | Cost part (after - before) | Jackknife t before costs |", "|---|---|---|---|---|---|"]
    for level in (1, 2, 3):
        for k in ("G",) if level == 1 else ("I", "W", "F", "D"):
            a, g = lv(n, "r", level, k), lv(n, "r_gross", level, k)
            o.append(f"| {level} | {k} | {f3(a.value)} | {f3(g.value)} | {f3(a.value - g.value)} | {f1(g.t)} |")
    return o


out = []
# ------------------------------------------------------------------ tool checks
out += ["## Tool checks", "", "| Check | Result | Pass |", "|---|---|---|"]
t4 = T["T4"]
out.append(f"| T3 identity G = I + M + N on every real table | {T['T3']['tables']} tables, largest error {T['T3']['max_identity_error']:.1e} | {'yes' if T['T3']['pass'] else 'NO'} |")
if "pooled" in t4:
    out.append(f"| T4 known case (KQ-01 skeptic 2; arena Live lots 10-06..12-24; 1 reproduction) | counts {t4['pooled_lots']:,} pooled lots (anchor 31,530), {t4['own_setups']} setups "
               f"(204), {t4['own_lots']:,} lots inside (30,388). Pooled active-minus-quiet gap {f3(t4['pooled']['mean_diff'])}R, day t {f1(t4['pooled']['day_t'])}, "
               f"{t4['pooled']['days']} sessions (target -0.059 within 0.015). Own-setup thirds {f3(t4['own']['mean_diff'])}R, day t {f1(t4['own']['day_t'])} "
               f"(target -0.013 within 0.015) | {'yes' if t4['pass'] else 'NO'} |")
else:
    out.append(f"| T4 known case | count anchors missed: {t4} | NO |")
for t in T["T5"]["by_cut"]:
    extra = ""
    if t.get("t5b_mean_F_inside_setup_session") is not None:
        extra = (f" T5b diagnostic: placebo mean of the gap inside (setup, session) cells {f3(t['t5b_mean_F_inside_setup_session'], 4)}R; "
                 f"real gap inside (setup, session) cells {f3(t['real_F_inside_setup_session'])}R (t {f1(t['real_F_inside_setup_session_t'])}) against level-2 F {f3(t['real_F_level2'])}R.")
    out.append(f"| T5 placebo {t['cut']} ({t['draws']:,} draws) | mean F {f3(t['mean_F'], 4)}R (sd {t['sd_F']:.4f}); share of draws with abs(t) above the 5% point "
               f"({t['crit_5pct']:.2f}) {100 * t['reject_share']:.1f}%; 99th percentile of abs(t) {t['p99_abs_t']:.2f}; Bonferroni bar {t['bonferroni_bar']:.2f} -> bar used "
               f"{t['bar_used']:.2f}; share of draws with abs(t of D) >= 2: {100 * t['share_abs_tD_ge2']:.1f}%.{extra} | mean {'yes' if t['mean_pass'] else 'NO'}; size "
               f"{'yes' if t['size_pass'] else 'no (bar raised)'} |")
out.append(f"| T6 F = dummy-variable regression (5 primary cuts, levels 2 and 3) | largest difference {T['T6']['max_difference']:.1e} | {'yes' if T['T6']['pass'] else 'NO'} |")
t7 = T["T7"]
out.append(f"| T7 panel anchors | {t7['arena_before']:,} / {t7['arena_since_to_1224']:,} arena lots before / since ARENA to 12-24; {t7['core_lots']} core lots, {t7['core_before13']} before 13:00 | {'yes' if t7['pass'] else 'NO'} |")
out += ["", "T1, T2 and T6 on synthetic lots: `code/analyst_a/test_setup_mix.py` (run before any real R; output in results_a/test_output.json).", ""]

# ------------------------------------------------------------------ primary cuts
TITLE = {"C1": "C1 — short stop width: wide third vs tight third (PROT-10 re-measured)", "C3": "C3 — spread / stop: low third vs high third (Live half of PROT-01, re-measured)",
         "C5": "C5 — since ARENA vs before", "C4": "C4 — with the tide vs against it (hindsight day tag; description only)",
         "C2": "C2 — the 3 gap-down core setups in Testing H: before 13:00 vs from 13:00 (PROT-08)"}
out += ["## Primary cuts (Source: Live, R after LR8 costs; arena only; order C1, C3, C5, C4, C2)", ""]
for v in V.itertuples():
    n, cut = v.n, v.cut; c = CC.iloc[n - 1]
    out += [f"### {TITLE[cut]}", "",
            f"Source: Live. Population: {c.population}; window {c.window} ({c.dates}); {c.lots_A:,} A lots, {c.lots_B:,} B lots, {c.lots_outside_gap:,} outside the gap; "
            f"{c.sessions} sessions. Published gap: {v.published}. {NOTE}", ""]
    out += bucket_table(B[B.n == n]) + [""]
    out += level_table(n, "r") + [""] + kept_lines(n, "r") + [""]
    if cut in ("C1", "C3"):
        out += ["Before-cost companion (Amendment A5.1; the word rests on R after costs):", ""] + gross_table(n) + [""]
    if cut == "C2":
        s3 = sm(n, "r", 3)
        out += [f"Level 3 here is setup x session and is a DESCRIPTION only (Amendment A5.2): {s3.groups} setup-sessions, {s3.groups_overlap} with lots on both sides of 13:00, "
                f"{s3.groups_A_only} before-only, {s3.groups_B_only} after-only. Sessions where a setup was stopped for the day before 13:00 can only be before-only, so the "
                "both-sides cells leave out the worst mornings.", ""]
    mod = " Modifier: inside part established (F clears the bar with G's sign)." if v.inside_part_established else " Modifier: F does not clear the Bonferroni bar."
    out += [f"**Word: {v.word}.** Step 1 screen: {v.step1}. Pooled gap G {f3(v.G)}R, jackknife t {f1(v.t_G)}. I {f3(v.I)}, W {f3(v.W)}, D = I - W {f3(v.D)} (t {f1(v.t_D)}); "
            f"F {f3(v.F)} (t {f1(v.t_F)}, bar {v.bonferroni_bar:.2f}).{mod} I and F differ in sign: {'yes' if v.I_and_F_differ_in_sign else 'no'}; word under the listed-order "
            f"reading of step 3 (if steps 1-2 were clear): {v.listed_order_word}. Level 3: inside share {f1(v.level3_inside_share)} against {f1(v.inside_share)} at level 2, F {f3(v.level3_F)} "
            f"-> level 3 {'moves' if v.level3_moves else 'does not move'} the answer.", ""]

# ------------------------------------------------------------------ C4 cells
out += ["## C4 side x day-type cells (Source: Live, arena; the day tag is known only at the close)", ""]
for wn, lab in (("ARENA-PUB", "12-02..12-24 (primary window, 17 sessions)"), ("ARENA", "12-02..12-31 (21 sessions)"), ("PRE", "10-06..12-01 (before ARENA, 40 sessions)")):
    q = C4[C4.window == wn]
    out += [f"Window {lab}:", ""] + bucket_table(q, "Cell") + [""]

# ------------------------------------------------------------------ description cells
out += ["## The 36 description cells (level 2 unless marked; flag only, never a verdict)", "",
        "p = two-sided p of the jackknife t of F (degrees of freedom as registered); BH = Benjamini-Hochberg at 10% over the 36 cells. Rows 40-41 are the W1 side table: "
        "What-if vs Live, two sources, both before costs, outside the Live table.", "",
        "| n | Block | Cut | Population | Window | R view | Lots A / B | Sessions | G (t) | I (t) | W (t) | F (t) | D (t) | F w/o best day | F best-day share | F w/o top 2 days | Level-3 I | Level-3 F (t) | Tally A / B better (groups) | p of F | BH 10% |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
for b in BH.itertuples():
    n = b.n; c = CC.iloc[n - 1]; view = W1V if n >= 40 else c.r_view
    g = {k: lv(n, view, 2, k) for k in "GIWFD"}; s2 = sm(n, view, 2); i3, f3_ = lv(n, view, 3, "I"), lv(n, view, 3, "F")
    rv = {"r": "after LR8 costs", "r_adjb": "market-adjusted, after LR8 costs"}.get(c.r_view, "before costs, two sources")
    out.append(f"| {n} | {c.block} | {c.cut} | {c.population} | {c.window} | {rv} | {c.lots_A:,} / {c.lots_B:,} | {c.sessions} | " +
               " | ".join(f"{f3(g[k].value)} ({f1(g[k].t)})" for k in "GIWFD") +
               f" | {f3(g['F'].wo_best)} | {gshare(g['F'])} | {f3(g['F'].wo_top2)} | {f3(i3.value)} | {f3(f3_.value)} ({f1(f3_.t)}) | "
               f"{s2.tally_A_better} / {s2.tally_B_better} ({s2.tally_groups}) | {b.p:.3f} | {'FLAG' if b.bh_flag else '-'} |")
out += ["", "Before-cost companion for the C1 / C3 description cells (Amendment A5.1):", "",
        "| n | Cut | Population | Window | G after / before costs | I after / before | W after / before | F after / before (t before) |", "|---|---|---|---|---|---|---|---|"]
for n in sorted(set(L[L.view == "r_gross"].n)):
    if n <= 5:
        continue
    c = CC.iloc[n - 1]
    out.append(f"| {n} | {c.cut} | {c.population} | {c.window} | " + " | ".join(f"{f3(lv(n, 'r', 2, k).value)} / {f3(lv(n, 'r_gross', 2, k).value)}" for k in "GIW") +
               f" | {f3(lv(n, 'r', 2, 'F').value)} / {f3(lv(n, 'r_gross', 2, 'F').value)} ({f1(lv(n, 'r_gross', 2, 'F').t)}) |")
out += ["", "## Buckets of the description cells (standard columns)", "",
        "For market-adjusted rows the first R column is the market-adjusted R after LR8 costs and the last column is the plain R after LR8 costs. Rows 40-41: R before costs; "
        "the blocked rows are What-if (NOT Live).", "",
        "| n | Cut | Population | Window | Bucket | Lots | Sessions | Avg R (row's view) | Avg R w/o best day | Best-day share | Day-clustered t | Avg R w/o top 2 days | Other view |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
for r in B[B.n > 5].itertuples():
    c = CC.iloc[r.n - 1]
    other = getattr(r, "avg_r_after_lr8", np.nan) if c.r_view == "r_adjb" else getattr(r, "avg_r_adjb", np.nan)
    ol = "after LR8 " if c.r_view == "r_adjb" else ("market-adj " if r.n < 40 else "")
    bs = "n/a (total <= 0)" if not np.isfinite(r.best_day_share) else pct(r.best_day_share)
    out.append(f"| {r.n} | {c.cut} | {c.population} | {c.window} | {r.bucket} | {r.lots:,} | {r.sessions} | {f3(r.avg_r)} | {f3(r.avg_wo_best_day)} | {bs} | {f1(r.day_t)} | "
               f"{f3(r.avg_wo_top2)} | {ol}{f3(other)} |")
(OUT / "TABLES.md").write_text("\n".join(out) + "\n")
print("tables written:", OUT / "TABLES.md", len(out), "lines")
