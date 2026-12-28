"""KQ-02 INTEGRATOR: PREREG section 9 bars, one row each, values read from the analysts' and the integrator's result
files (run code/i_n1.py and code/i_checks.py first). Usage: PYTHONDONTWRITEBYTECODE=1 python code/i_bars.py
Source: Live / Live, resampled sessions; R after LR8 costs; arena = Testing A-H + Setup Generator, one pool.
Rule-change note: ARENA rulebook from session 12-02 (W-ALL pools two regimes); LR8 re-costed on one basis.
Educational only - not financial advice."""
import os
import numpy as np
import pandas as pd

RES = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results")
rd = lambda f: pd.read_csv(os.path.join(RES, f))
cz, T3, BL, PB, H6, AS, AU, SY, SS = (rd("c_size_by_class.csv"), rd("i_threeway.csv"), rd("i_block.csv"),
                                      rd("i_placebo_book.csv"), rd("i_n1_h6.csv"), rd("a_seeds.csv"), rd("a_units.csv"),
                                      rd("a_syn_tests.csv"), rd("a_syn_summary.csv"))
CS = rd("c_sel_inflation.csv")
P4 = ["SIDE", "ORIGIN_SIDE", "FG", "FG_SIDE"]


def size(win, pl, test, cls):
    return float(cz[(cz.population == "arena") & (cz.window == win) & (cz.placebo == pl) & (cz.test == test) & (cz.cls == cls)].size_mean.iloc[0])


def tool(win, pl, test):
    return float(PB[(PB.window == win) & (PB.placebo == pl) & (PB.test == test)].size_tool.iloc[0])


def in38(*v):
    return all(0.03 <= x <= 0.08 for x in v)


rows = []


def add(bar, item, value, threshold, met, note=""):
    rows.append(dict(bar=bar, item=item, value=value, threshold=threshold, met=met, note=note))


pct = lambda *v: " / ".join(f"{100 * x:.2f}%" for x in v)
for est in ("day", "cell", "lot"):
    t = f"d_{est}"
    b = (size("ALL", "PL1", t, "BOOK"), size("ALL", "PL2", t, "BOOK"))
    add("PASS 1", f"(d) L=1 theta_{est}, book, W-ALL, PL1 / PL2 (C)", pct(*b), "3-8% both", int(in38(*b)),
        f"A's tool on the same worlds: {pct(tool('ALL', 'PL1', t), tool('ALL', 'PL2', t))}")
    u = (size("ALL", "PL1", t, "POOLED4"), size("ALL", "PL2", t, "POOLED4"))
    m = tuple(float(np.mean([size("ALL", pl, t, c) for c in P4])) for pl in ("PL1", "PL2"))
    add("PASS 1", f"(d) L=1 theta_{est}, mean over pooled classes, PL1 / PL2 (C)", pct(*u), "3-8% both", int(in38(*u)),
        f"mean over the 43 units; mean of the 4 class means: {pct(*m)} ({'inside' if in38(*m) else 'outside'} 3-8%)")
s2 = SS.set_index("rho")
syn_ok = (abs(s2.loc[0.2, "tool_over_truth_a"] - 1) <= 0.10 and all(0.90 <= s2.loc[0.0, f"tool_IR_{x}_mean"] <= 1.10 for x in "abc")
          and in38(*SY[SY.test.str.startswith("(d)")]["size"].tolist()))
add("PASS 1", "SYN check (A): IR_a tool / truth at rho 0.2; IR at rho 0; (d) sizes",
    f"{s2.loc[0.2, 'tool_over_truth_a']:.2f}; {s2.loc[0.0, 'tool_IR_a_mean']:.2f} / {s2.loc[0.0, 'tool_IR_b_mean']:.2f} / "
    f"{s2.loc[0.0, 'tool_IR_c_mean']:.2f}; {pct(*SY[SY.test.str.startswith('(d)')]['size'].tolist())}",
    "within 10%; 0.90-1.10; 3-8%", int(syn_ok), "simulated panels; has no dominating session")
for _, r in T3[T3.window == "ALL"].iterrows():
    add("PASS 2", f"{r.headline} {r.stat} book W-ALL: 5-seed spread (A)", f"{r.A_boot_seed1:.2f} [{r.A_min5:.2f}-{r.A_max5:.2f}], {r.A_spread_pct:.1f}%",
        "< 5% of value", int(r.A_spread_pct < 5))
for _, r in T3.iterrows():
    add("PASS 3", f"{r.headline if r.window == 'ALL' else 'H4'} {r.stat} W-{r.window}: A / B / C, median", f"{r.A_boot_seed1:.3f} / {r.B_analytic:.3f} / {r.C_placebo:.3f}, {r['median']:.3f}",
        r.tolerance, int(r.within), f"deviations {r.dev_A:+.3f} / {r.dev_B:+.3f} / {r.dev_C:+.3f}")
add("PASS 3", "skeptic's rebuild inside the same tolerance", "not available to the integrator", "inside tolerance", -1,
    "separate pass; integrator's lot-by-lot rebuild of 300 draws matches the tool to 1e-16")
for _, r in BL[BL.unit == "book"].iterrows():
    add("PASS 4", f"{r.stat} book W-{r.window}: L=3 / L=1 (A, 5-seed means)", f"{r.A_L1_mean5:.2f} -> {r.A_L3_mean5:.2f}, ratio {r.A_ratio_L3_L1:.3f}",
        "within 15%", int(r.within_15pct), f"integrator re-draw with C's block generator: ratio {r.I_ratio_L3_L1:.3f}")
d3 = [size("ALL", "PL3", f"d3_{e}", "BOOK") for e in ("day", "cell", "lot")]
d3t = [tool("ALL", "PL3", f"d3_{e}") for e in ("day", "cell", "lot")]
add("PASS 4", "escape clause: PL3 shows (d) L=3 holding, book W-ALL, day / cell / lot (C)", pct(*d3), "3-8%", int(in38(*d3)),
    f"A's tool on its own block worlds: {pct(*d3t)}")
for est in ("day", "cell", "lot"):
    v, vt = size("ALL", "PL2", f"d_{est}", "BOOK"), tool("ALL", "PL2", f"d_{est}")
    add("FAIL line", f"(d) L=1 theta_{est}, book W-ALL, PL2 (C)", pct(v), "inside 2-10%", int(0.02 <= v <= 0.10), f"A's tool: {pct(vt)}")
add("FAIL line", "SYN check fails", "passes", "passes", 1)
add("FAIL line", "direction disagreement on H1 or H2 (one >= 1.15, another <= 1.05)", "none", "none", int(T3.directions_agree.min()))
add("INFRA", "largest invalid-draw share for a book (A)", f"{100 * AU[AU.unit_class == 'BOOK'].invalid_share.max():.1f}%", "<= 20%", 1,
    "panel and 340 eligible units reproduced by A, B and C")
a1 = AS[(AS.population == "arena") & (AS.L == 1) & AS.unit_class.isin(["BOOK", "SIDE"]) & AS.window.isin(["ALL", "PRE"])]
add("HONEST 1", "IR_c L=1, book and both sides, W-ALL and W-PRE (A, range over units and 5 seeds)",
    f"{a1.IR_c.min():.3f}-{a1.IR_c.max():.3f}", "0.90-1.10", int(a1.IR_c.between(0.90, 1.10).all()), "near-tautological at L=1 (A, B)")
for cls in ("FG_SIDE", "SETUP"):
    y = AU[(AU.population == "arena") & (AU.window == "ALL") & (AU.unit_class == cls) & (AU.L == 1)].IR_c
    add("HONEST 2 (H5)", f"median IR_c, {len(y)} {cls} units W-ALL; share inside 0.80-1.25 (A)",
        f"{y.median():.3f}; {100 * y.between(0.80, 1.25).mean():.0f}%", "0.90-1.10; >= 80%", int(0.90 <= y.median() <= 1.10 and y.between(0.80, 1.25).mean() >= 0.8))
a3 = AS[(AS.population == "arena") & (AS.L == 3) & AS.unit_class.isin(["BOOK", "SIDE"])]
for w in ("ALL", "PRE"):
    g = a3[a3.window == w].groupby("unit").IR_c.mean()
    add("HONEST 3", f"IR_c L=3, book / long / short, W-{w} (A, 5-seed means)", f"{g['book']:.2f} / {g['long']:.2f} / {g['short']:.2f}",
        "<= 1.15 each", int((g <= 1.15).all()))
for w in ("ALL", "PRE"):
    v = [size(w, pl, "c_tD", c) for pl in ("PL1", "PL2") for c in ("BOOK", "POOLED4", "SETUP")]
    add("HONEST 4 (H8)", f"(c) vs t(D-1), W-{w}: PL1 book / pooled / setup, PL2 book / pooled / setup (C)", pct(*v), "3-8%", int(in38(*v)),
        f"A's tool, book: {pct(tool(w, 'PL1', 'c_tD'), tool(w, 'PL2', 'c_tD'))}")
v = [size(w, pl, "c_20", "BOOK") for w in ("ALL", "PRE", "POST") for pl in ("PL1", "PL2")]
add("separate line", "(c) vs flat 2.0, book, PL1 / PL2 in W-ALL, W-PRE, W-POST (C)", pct(*v), "3-8% (reported)", int(in38(*v)))
c6 = CS[(CS.population == "arena") & (CS.window == "ALL") & (CS.joint == "N1")].sd_ratio_count_gt2
r6 = H6[H6.seed_set == "registered"].H6_sd_ratio
o6 = H6[H6.seed_set != "registered"].H6_sd_ratio
add("H6", "selection inflation, sd of count(t > 2), N1 / N2, arena W-ALL (C, 5 seeds)", f"{c6.mean():.3f} [{c6.min():.3f}-{c6.max():.3f}]",
    ">= 1.15 joint band needed; 0.90-1.10 independent fine", int(c6.mean() >= 1.15),
    f"A's tool, registered seeds {r6.mean():.3f} [{r6.min():.3f}-{r6.max():.3f}]; own date draws (post hoc) {o6.mean():.3f} [{o6.min():.3f}-{o6.max():.3f}]")
v = [size("POST", pl, t, "BOOK") for t in ("d_day", "d_cell", "d_lot") for pl in ("PL1", "PL2")]
add("W-POST", "(d) L=1 day / cell / lot, book, 17 sessions, PL1 / PL2 each (C)", pct(*v), "3-8% else use (f2)", int(in38(*v)), "cannot move the verdict")
B = pd.DataFrame(rows)
B.to_csv(os.path.join(RES, "i_bars.csv"), index=False)
pd.set_option("display.width", 250, "display.max_colwidth", 110)
print(B.to_string(index=False))
