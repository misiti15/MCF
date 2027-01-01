"""Educational only - not financial advice.

KQ-16 analyst B, step 2: the registered read-out from B's own lot table (b_build.py) with B's own split (b_split.py).
  --counts : lot / session / setup counts per configuration only (no R read); compared with data/cut_counts.csv
  (default): 5 primary configurations + B's pre-declared secondaries (market-adjusted 10, own-setup thirds 4,
             Graveyard 6, W1 2 = 22), tool checks T3 / T7 on real tables, placebo T5 (1,000 draws per cut).
Run with cwd = code-branch checkout:
  PYTHONPATH=$S/pylib python3 b_score.py <b_outdir> <run folder> [--counts]
"""
import json, os, sys
import numpy as np, pandas as pd
from scipy import stats as st
sys.path.insert(0, os.getcwd())
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from b_split import split, rob, fe_regression

BD, RUN = sys.argv[1], sys.argv[2]
COUNTS = "--counts" in sys.argv
L = pd.read_parquet(os.path.join(BD, "lots_b.parquet"))
WI = pd.read_parquet(os.path.join(BD, "whatif_b.parquet"))
WIN = {"PUB-1119": ("2026-10-06", "2026-11-19"), "FULL": ("2026-10-06", "2026-12-31"),
       "ARENA-PUB": ("2026-12-02", "2026-12-24"), "ARENA": ("2026-12-02", "2026-12-31"),
       "TO-1224": ("2026-10-06", "2026-12-24")}
BONF = {"C1": 2.74, "C3": 2.74, "C2": 2.80, "C5": 2.92, "C4": 4.03}
RULES = ("Rule changes inside the window: FD windows 10-12; stacking / re-entry 10-13/14; twin cap and -2R limit "
         "10-20; latch, ST-A 10-23; -2R latch Primary 10-29; CF cost filter 10-30; LR1 / LR3 / LR8 11-12 (rows before "
         "it carry the MODELLED LR8 cost); TSZ1 11-17; C3 rules 11-19; stop rounding, FOOTRACE-EXIT 11-20; BRAKE-BURST "
         "11-23; **ARENA one rulebook 12-02**; HALT-SCALE 12-03; Friday Graveyard moves 12-07 / 12-14 / 12-21.")


def own_thirds(d, var):
    """Inside each setup with >= 30 lots: rank on var (ties by entry time), three equal parts. 1 bot, 2 mid, 3 top."""
    d = d.sort_values(["t_in", "ord", "id"]).copy()
    n = d.groupby("strategy")[var].transform("size")
    single = d.groupby("strategy")[var].transform("nunique") <= 1
    d = d[(n >= 30) & ~single].copy()
    rk = d.groupby("strategy")[var].rank(method="first")
    nn = d.groupby("strategy")[var].transform("size")
    d["third"] = np.ceil(3 * rk / nn).astype(int).clip(1, 3)
    return d, int(((n >= 30) & single).sum())


def population(cut, who, window):
    """Returns (lots in the population and window, flag Series: 1 = A, 0 = B, NaN = outside the gap)."""
    a, b = WIN[window]
    d = L[(L.date >= a) & (L.date <= b)]
    d = d[d.graveyard == 1] if who == "graveyard" else d[d.graveyard == 0]
    if who == "testing_h":
        d = d[d.acct == "primary"]
    if cut in ("C1", "C1own"):
        d = d[d.side_lbl == "short"]
    if cut in ("C3", "C3own"):
        d = d[d.spread_frac.notna()]
    if cut == "C1":
        f = d.c1_third.map({"wide": 1.0, "tight": 0.0})
    elif cut == "C3":
        f = d.c3_third.map({"low": 1.0, "high": 0.0})
    elif cut == "C2":
        d = d[d.c2_core == 1]
        f = d.before13.astype(float)
    elif cut == "C4":
        f = d.c4_tide.map({"with": 1.0, "against": 0.0})
    elif cut == "C5":
        f = d.arena_era.astype(float)
    elif cut == "C1own":
        npop = len(d)
        d, _ = own_thirds(d, "stop_pct")
        f = d.third.map({3: 1.0, 1: 0.0})
        d.attrs["npop"] = npop
    elif cut == "C3own":
        npop = len(d)
        d, _ = own_thirds(d, "spread_frac")
        f = d.third.map({1: 1.0, 3: 0.0})
        d.attrs["npop"] = npop
    return d, f


CONFIGS = [  # n (row of data/cut_counts.csv), block, cut, who, window, view
    (1, "primary", "C1", "arena", "PUB-1119", "r"), (3, "primary", "C3", "arena", "PUB-1119", "r"),
    (5, "primary", "C5", "arena", "TO-1224", "r"), (4, "primary", "C4", "arena", "ARENA-PUB", "r"),
    (2, "primary", "C2", "testing_h", "PUB-1119", "r"),
    (20, "market-adjusted", "C1", "arena", "PUB-1119", "r_adjb"), (21, "market-adjusted", "C1", "arena", "FULL", "r_adjb"),
    (24, "market-adjusted", "C3", "arena", "PUB-1119", "r_adjb"), (25, "market-adjusted", "C3", "arena", "FULL", "r_adjb"),
    (28, "market-adjusted", "C5", "arena", "TO-1224", "r_adjb"), (29, "market-adjusted", "C5", "arena", "FULL", "r_adjb"),
    (26, "market-adjusted", "C4", "arena", "ARENA-PUB", "r_adjb"), (27, "market-adjusted", "C4", "arena", "ARENA", "r_adjb"),
    (22, "market-adjusted", "C2", "testing_h", "PUB-1119", "r_adjb"), (23, "market-adjusted", "C2", "testing_h", "FULL", "r_adjb"),
    (30, "own-setup thirds", "C1own", "arena", "PUB-1119", "r"), (31, "own-setup thirds", "C1own", "arena", "FULL", "r"),
    (32, "own-setup thirds", "C3own", "arena", "PUB-1119", "r"), (33, "own-setup thirds", "C3own", "arena", "FULL", "r"),
    (34, "graveyard", "C1", "graveyard", "FULL", "r"), (35, "graveyard", "C3", "graveyard", "FULL", "r"),
    (36, "graveyard", "C4", "graveyard", "FULL", "r"), (37, "graveyard", "C5", "graveyard", "FULL", "r"),
    (38, "graveyard", "C1", "graveyard", "PUB-1119", "r"), (39, "graveyard", "C3", "graveyard", "PUB-1119", "r"),
]


def w1_table(who):
    a, b = WIN["PUB-1119"]
    if who == "testing_h":
        t = L[(L.acct == "primary") & (L.date <= b)]
        w = WI[WI.acct == "primary"]
    else:
        t = L[(L.graveyard == 0) & (L.date <= b)]
        w = WI[(WI.graveyard == 0) & ~WI.dup_arena]
    d = pd.concat([pd.DataFrame({"strategy": t.strategy, "date": t.date, "tb3": t.tb3, "x": t.r_gross, "flag": 1.0}),
                   pd.DataFrame({"strategy": w.strategy, "date": w.date, "tb3": w.tb3, "x": w.r_multiple, "flag": 0.0})],
                  ignore_index=True)
    return d


def counts_row(d, f, grp):
    k = f.notna()
    dd, ff = d[k], f[k].astype(int)
    g = dd.groupby(grp)
    nA = ff.groupby(dd[grp]).sum()
    nB = g.size() - nA
    ge = nA.index[(nA >= 10) & (nB >= 10)]
    return {"lots_population": d.attrs.get("npop", len(d)), "lots_A": int(ff.sum()), "lots_B": int((1 - ff).sum()),
            "sessions": dd.date.nunique(), "sessions_A": dd[ff == 1].date.nunique(),
            "sessions_B": dd[ff == 0].date.nunique(), "setups": dd[grp].nunique(),
            "setups_overlap": int(((nA > 0) & (nB > 0)).sum()), "setups_ge10_each": len(ge),
            "lot_share_ge10": round(float(dd[grp].isin(ge).mean()), 4),
            "sessions_ge10": dd[dd[grp].isin(ge)].date.nunique()}


if COUNTS:
    ref = pd.read_csv(os.path.join(RUN, "data", "cut_counts.csv")).set_index("n")
    cols = ["lots_population", "lots_A", "lots_B", "sessions", "sessions_A", "sessions_B", "setups", "setups_overlap",
            "setups_ge10_each", "lot_share_ge10", "sessions_ge10"]
    rows, bad = [], 0
    for n, block, cut, who, window, view in CONFIGS:
        d, f = population(cut, who, window)
        c = counts_row(d, f, "strategy")
        diff = [k for k in cols if abs(float(c[k]) - float(ref.loc[n, k])) > 1e-4]
        bad += bool(diff)
        rows.append({"n": n, "block": block, "cut": cut, "who": who, "window": window, **c,
                     "differs_from_built": ";".join(f"{k}: B {c[k]} built {ref.loc[n, k]}" for k in diff)})
    for n, who in ((40, "testing_h"), (41, "arena")):
        d = w1_table(who)
        f = d.flag
        nA = f.groupby(d.strategy).sum(); nB = d.groupby("strategy").size() - nA
        c = {"lots_A": int(f.sum()), "lots_B": int((1 - f).sum()), "setups": d.strategy.nunique(),
             "setups_overlap": int(((nA > 0) & (nB > 0)).sum()), "setups_ge10_each": int(((nA >= 10) & (nB >= 5)).sum())}
        diff = [k for k in c if abs(float(c[k]) - float(ref.loc[n, k])) > 1e-4]
        bad += bool(diff)
        rows.append({"n": n, "block": "W1", "cut": "W1", "who": who, "window": "PUB-1119", **c,
                     "differs_from_built": ";".join(f"{k}: B {c[k]} built {ref.loc[n, k]}" for k in diff)})
    out = pd.DataFrame(rows)
    os.makedirs(os.path.join(RUN, "data", "analyst_b"), exist_ok=True)
    out.to_csv(os.path.join(RUN, "data", "analyst_b", "counts_b.csv"), index=False)
    print(out[["n", "cut", "who", "window", "lots_A", "lots_B", "sessions", "setups", "setups_ge10_each",
               "differs_from_built"]].to_string())
    print("configurations with a count difference from data/cut_counts.csv:", bad, "of", len(rows))
    sys.exit(0)

# ======================================================================================= scoring
OUTD = os.path.join(RUN, "data", "analyst_b")
os.makedirs(OUTD, exist_ok=True)
res, md = [], []
P = lambda *a: md.append(" ".join(str(x) for x in a))
fmt = lambda x, k=3: "n/a" if x is None or (isinstance(x, float) and not np.isfinite(x)) else f"{x:+.{k}f}"


def dof(cut, s):
    if cut in ("C4", "C5"):
        return max(1, min(s["sessions_A_flag"], s["sessions_B_flag"]) - 1)
    return s["n_sessions"] - 1


def verdict(cut, s):
    """PREREG A3, level 2, primary window, in order."""
    whole = cut in ("C4", "C5")
    if (s["V"] < 0.20 or s["share_ge10"] < 0.30 or s["sessions_ge10"] < 15
            or (whole and min(s["sessions_A_flag"], s["sessions_B_flag"]) < 5)):
        return "cannot tell"
    if s["G"] < 0 or not abs(s["t_G"]) >= 2:
        return "pooled gap not re-measured"
    same = np.sign(s["F"]) == np.sign(s["G"])
    if np.sign(s["I"]) != np.sign(s["F"]):
        return "depends on setup weighting"
    if s["D"] >= 0 and same:
        w = "inside setups (firm)" if s["t_D"] >= 2 else "leaning inside setups"
    else:
        w = "which-setup effect (firm)" if s["t_D"] <= -2 else "leaning which-setup"
    if same and abs(s["t_F"]) >= s["bar"]:
        w += ", inside part established"
    return w


def level_rows(d, f, view, cut, paired, min_b=10):
    k = f.notna()
    dd, ff = d[k], f[k].astype(int)
    g3 = dd.strategy + "|" + (dd.date if cut == "C2" else dd.tb3)
    s2 = split(dd.date, dd.strategy, ff, dd[view], paired=paired, min_b=min_b)
    s3 = split(dd.date, g3, ff, dd[view], paired=paired, min_b=min_b)
    return dd, ff, s2, s3


def bucket_table(rows):
    P("| Bucket | Lots | Sessions | Avg R | Avg R w/o best day | Best-day share | Day t | Avg R w/o top 2 days |")
    P("|---|---|---|---|---|---|---|---|")
    for name, b in rows:
        if not b.get("lots"):
            P(f"| {name} | 0 | 0 | | | | | |")
            continue
        sh = "n/a (total <= 0)" if b["best_share"] is None else f"{100 * b['best_share']:.0f}%"
        P(f"| {name} | {b['lots']:,} | {b['sessions']} | {fmt(b['avg'])} | {fmt(b['wo_best'])} | {sh} | "
          f"{fmt(b['day_t'], 2)} | {fmt(b['wo_top2'])} |")


def gap_table(s2, s3, l3name, paired):
    P("| Level | G pooled | I inside | W which-setup | F fixed-effects | D = I - W | t(G) | t(I) | t(W) | t(F) | t(D) | "
      "F w/o best day | F w/o top 2 | F best-day share | I / G | groups (overlap / A-only / B-only) | lots in overlap |"
      + (" paired day t of G (n) | paired day t of F (n) |" if paired else ""))
    P("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|" + ("---|---|" if paired else ""))
    for nm, s in (("2 setup", s2), ("3 " + l3name, s3)):
        bs = s["bestshare_F"]
        bs = "> 100%" if bs > 1 else f"{100 * bs:.0f}%"
        P(f"| {nm} | {fmt(s['G'])} | {fmt(s['I'])} | {fmt(s['W'])} | {fmt(s['F'])} | {fmt(s['D'])} | {fmt(s['t_G'], 2)} | "
          f"{fmt(s['t_I'], 2)} | {fmt(s['t_W'], 2)} | {fmt(s['t_F'], 2)} | {fmt(s['t_D'], 2)} | {fmt(s['wo1_F'])} | "
          f"{fmt(s['wo2_F'])} | {bs} | {s['I'] / s['G']:.2f} | {s['groups']} ({s['overlap']} / {s['A_only']} / "
          f"{s['B_only']}) | {s['lots_overlap']:,} |"
          + (f" {fmt(s['paired_t_G'], 2)} ({s['paired_n_G']}) | {fmt(s['paired_t_F'], 2)} ({s['paired_n_F']}) |"
             if paired else ""))
    bg = "> 100%" if s2["bestshare_G"] > 1 else f"{100 * s2['bestshare_G']:.0f}%"
    P(f"\nPooled gap G {fmt(s2['G'])} (jackknife t {fmt(s2['t_G'], 2)}; w/o best day {fmt(s2['wo1_G'])}, w/o top 2 days "
      f"{fmt(s2['wo2_G'])}, best-day share {bg}). "
      f"Tally over setups with enough lots each side: {s2['ge10']} setups ({s2['lots_ge10']:,} lots, "
      f"{100 * s2['share_ge10']:.0f}% of A + B, {s2['sessions_ge10']} sessions): A better in {s2['tally_up']}, worse in "
      f"{s2['tally_dn']}, sign test p {s2['sign_p']:.3f}. V {s2['V']:.2f}. Identity error {s2['identity_err']:.1e}.")


NAMES = {"C1": ("wide third", "tight third", "short stop width"), "C3": ("low third", "high third", "spread / stop"),
         "C5": ("since ARENA", "before ARENA", "since vs before ARENA"),
         "C4": ("with the tide", "against the tide", "tide"), "C2": ("before 13:00", "from 13:00", "core before 13:00"),
         "C1own": ("own-setup top third (widest)", "own-setup bottom third", "short stop width, own-setup thirds"),
         "C3own": ("own-setup bottom third (lowest)", "own-setup top third", "spread / stop, own-setup thirds")}
WHO = {"arena": "arena (Testing A-H + Setup Generator)", "graveyard": "Graveyard (own table, never pooled)",
       "testing_h": "the 3 gap-down core setups in Testing H"}
VIEW = {"r": "R after LR8 costs", "r_adjb": "market-adjusted R after LR8 costs (analyst B's own beta and SPY return)"}
ident = []
for n, block, cut, who, window, view in CONFIGS:
    d, f = population(cut, who, window)
    base = cut[:2]
    paired = base in ("C1", "C2", "C3")
    dd, ff, s2, s3 = level_rows(d, f, view, cut, paired)
    for s in (s2, s3):
        s["sessions_A_flag"], s["sessions_B_flag"] = s["sessions_A"], s["sessions_B"]
    df_ = dof(base, s2)
    s2["df"] = df_
    s2["p_F"] = float(2 * st.t.sf(abs(s2["t_F"]), df_)) if np.isfinite(s2["t_F"]) else float("nan")
    s2["bar"] = BONF[base]
    ident += [s2["identity_err"], s3["identity_err"]]
    row = {"n": n, "block": block, "cut": cut, "who": who, "window": window, "view": view, "level2": s2, "level3": s3}
    a, b = WIN[window]
    P(f"\n### Configuration {n}: {cut} {NAMES[cut][2]} - {block} - {WHO[who]} - {window} ({a}..{b})")
    P(f"\nSource: **Live** lots, {VIEW[view]}. A = {NAMES[cut][0]}, B = {NAMES[cut][1]}. {RULES}\n")
    rows = [("A " + NAMES[cut][0], rob(dd[ff == 1].date, dd[ff == 1][view])),
            ("B " + NAMES[cut][1], rob(dd[ff == 0].date, dd[ff == 0][view]))]
    out = d[f.isna()]
    if len(out):
        rows.append(("outside the gap (middle third / flat days), description", rob(out.date, out[view])))
    row["buckets"] = {k: v for k, v in rows}
    bucket_table(rows)
    P("")
    gap_table(s2, s3, "setup x session (description only)" if cut == "C2" else "setup x time bucket", paired)
    if block == "primary":
        s2["word"] = verdict(base, s2)
        P(f"\n**Word (A3, level 2): {s2['word']}.** Bonferroni bar on t(F): {s2['bar']} (df {df_}); t(F) {fmt(s2['t_F'], 2)}. "
          f"Level 3: inside share {s3['I'] / s3['G']:.2f} against {s2['I'] / s2['G']:.2f} at level 2; F {fmt(s3['F'])} "
          f"against {fmt(s2['F'])}.")
    else:
        P(f"\nDescription only. Level-2 F p-value {s2['p_F']:.4f} (df {df_}).")
    if base in ("C1", "C3") and view == "r":
        _, _, g2, g3 = level_rows(d, f, "r_gross", cut, paired)
        row["gross2"], row["gross3"] = g2, g3
        P("\nBefore-cost companion (A5.1; `r_gross`, description):\n")
        P("| Level | G | I | W | F | t(G) | t(I) | t(W) | t(F) | cost part of G | cost part of I | cost part of F |")
        P("|---|---|---|---|---|---|---|---|---|---|---|---|")
        for nm, g, s in (("2 setup", g2, s2), ("3 setup x time bucket", g3, s3)):
            P(f"| {nm} | {fmt(g['G'])} | {fmt(g['I'])} | {fmt(g['W'])} | {fmt(g['F'])} | {fmt(g['t_G'], 2)} | "
              f"{fmt(g['t_I'], 2)} | {fmt(g['t_W'], 2)} | {fmt(g['t_F'], 2)} | {fmt(s['G'] - g['G'])} | "
              f"{fmt(s['I'] - g['I'])} | {fmt(s['F'] - g['F'])} |")
    if cut == "C2":
        cnt = dd.groupby(["strategy", "date"]).before13.agg(["sum", "size"])
        bo = int((cnt["sum"] == cnt["size"]).sum()); ao = int((cnt["sum"] == 0).sum())
        P(f"\nSetup-sessions: {len(cnt)}; both sides of 13:00 {len(cnt) - bo - ao}, before-only {bo}, after-only {ao}. "
          f"No-overlap line N at level 3: {fmt(s3['N'])}. Afternoon lots exist only where the setup was not already "
          "stopped for the day, so both-sides cells leave out the worst mornings (A5.2).")
    if base == "C4":
        P("\nSide x day-type cells (hindsight tag: SPY 09:49 close to the calendar close, +-0.25%; a description, never a signal):\n")
        a_, b_ = WIN[window]
        z = L[(L.date >= a_) & (L.date <= b_) & (L.graveyard == (1 if who == "graveyard" else 0))]
        bucket_table([(f"{sd} on {td} days", rob(z[(z.side_lbl == sd) & (z.tide3 == td)].date,
                                                 z[(z.side_lbl == sd) & (z.tide3 == td)][view]))
                      for td in ("up", "flat", "down") for sd in ("long", "short")])
    res.append(row)

# ---------------------------------------------------------------- W1 (What-if vs Live, two sources, before costs)
for n, who in ((40, "testing_h"), (41, "arena")):
    d = w1_table(who)
    ff = d.flag.astype(int)
    s2 = split(d.date, d.strategy, ff, d.x, min_a=10, min_b=5)
    s3 = split(d.date, d.strategy + "|" + d.tb3, ff, d.x, min_a=10, min_b=5)
    s2["df"] = s2["n_sessions"] - 1
    s2["p_F"] = float(2 * st.t.sf(abs(s2["t_F"]), s2["df"]))
    ident += [s2["identity_err"], s3["identity_err"]]
    P(f"\n### Configuration {n}: side table W1 - What-if vs Live, TWO SOURCES - "
      f"{'Testing H' if who == 'testing_h' else 'all arena accounts'} - PUB-1119 (2026-10-06..2026-11-19)")
    P("\nA = taken **Live** lots (`r_gross`, before costs); B = spread-gate blocks, **What-if** rows (journal run 2, "
      "simulated outcome, `r_multiple`, no costs). Both before costs, which understates the gate. Outside the Live "
      "table and outside every verdict. Not a 'rule saved / cost R' figure. " + RULES + "\n")
    rows = [("A taken (Live, before costs)", rob(d[ff == 1].date, d[ff == 1].x)),
            ("B blocked (What-if, before costs)", rob(d[ff == 0].date, d[ff == 0].x))]
    bucket_table(rows)
    P("")
    gap_table(s2, s3, "setup x time bucket", False)
    P(f"\nDescription only (tally rule here: >= 10 taken and >= 5 blocked). Level-2 F p-value {s2['p_F']:.4f} (df {s2['df']}).")
    res.append({"n": n, "block": "W1", "cut": "W1", "who": who, "window": "PUB-1119", "view": "before costs",
                "level2": s2, "level3": s3, "buckets": dict(rows)})

# ---------------------------------------------------------------- Benjamini-Hochberg over B's description cells
desc = [r for r in res if r["block"] != "primary"]
ps = np.array([r["level2"]["p_F"] for r in desc])
o = np.argsort(ps)
m = len(ps)
passed = np.zeros(m, bool)
kmax = -1
for rank, i in enumerate(o, 1):
    if ps[i] <= 0.10 * rank / m:
        kmax = rank
passed[o[:max(kmax, 0)]] = True
for r, ok in zip(desc, passed):
    r["level2"]["bh10_within_B22"] = bool(ok)
    r["level2"]["bh10_vs_36"] = bool(r["level2"]["p_F"] <= 0.10 * (1 + int((ps < r["level2"]["p_F"]).sum())) / 36)

# ---------------------------------------------------------------- T3, T7, T6 on a real table, T5 placebo
checks = {"T3_max_identity_err": float(max(ident)), "T3_pass": bool(max(ident) < 1e-9)}
ar = L[L.graveyard == 0]
cc = L[(L.acct == "primary") & (L.c2_core == 1) & (L.date <= "2026-11-19")]
t7 = [int((ar.arena_era == 0).sum()), int(((ar.arena_era == 1) & (ar.date <= "2026-12-24")).sum()), len(cc),
      int(cc.before13.sum())]
checks["T7"] = t7
checks["T7_pass"] = t7 == [24865, 6966, 530, 428]
d, f = population("C1", "arena", "PUB-1119")
k = f.notna()
checks["T6_real_diff"] = abs(res[0]["level2"]["F"] - fe_regression(d[k].strategy, f[k], d[k].r))
checks["T6_pass"] = bool(checks["T6_real_diff"] < 1e-8)

rng = np.random.default_rng(1601)
NDRAW = 1000
plac = {}
for n, block, cut, who, window, view in CONFIGS[:5]:
    d, f = population(cut, who, window)
    s2 = res[[r["n"] for r in res].index(n)]["level2"]
    tf, ff_ = [], []
    if cut in ("C1", "C2", "C3"):
        k = f.notna()
        dd = d[k]
        flag = f[k].to_numpy().astype(int)
        cell = pd.factorize(dd.strategy + "|" + dd.date)[0]
        base_order = np.argsort(cell, kind="stable")
        fsorted = flag[base_order]
        dates, grp, r = dd.date.to_numpy(), dd.strategy.to_numpy(), dd[view].to_numpy()
        for _ in range(NDRAW):
            o2 = np.lexsort((rng.random(len(cell)), cell))
            nf = np.empty(len(cell), int)
            nf[o2] = fsorted                                   # a permutation of the flags inside each cell
            s = split(dates, grp, nf, r)
            tf.append(s["t_F"]); ff_.append(s["F"])
    else:
        a, b = WIN[window]
        z = L[(L.date >= a) & (L.date <= b) & (L.graveyard == 0)]
        sess = np.array(sorted(z.date.unique()))
        lab = z.drop_duplicates("date").set_index("date").loc[sess, "tide3" if cut == "C4" else "arena_era"].to_numpy()
        for _ in range(NDRAW):
            mp = dict(zip(sess, rng.permutation(lab)))
            x = z.date.map(mp)
            if cut == "C4":
                nf = np.where(x == "flat", np.nan, np.where(((x == "up") & (z.side > 0)) | ((x == "down") & (z.side < 0)), 1.0, 0.0))
            else:
                nf = x.to_numpy().astype(float)
            kk = np.isfinite(nf)
            s = split(z.date.to_numpy()[kk], z.strategy.to_numpy()[kk], nf[kk].astype(int), z[view].to_numpy()[kk])
            tf.append(s["t_F"]); ff_.append(s["F"])
    tf, ff_ = np.array(tf), np.array(ff_)
    crit = float(st.t.ppf(0.975, s2["df"]))
    plac[cut] = {"draws": NDRAW, "mean_F": float(np.nanmean(ff_)), "sd_F": float(np.nanstd(ff_)),
                 "share_abs_t_above_5pct_point": float(np.nanmean(np.abs(tf) > crit)), "crit": crit,
                 "p99_abs_t": float(np.nanpercentile(np.abs(tf), 99)), "bar": BONF[cut],
                 "mean_pass": bool(abs(np.nanmean(ff_)) < 0.005),
                 "reject_pass": bool(np.nanmean(np.abs(tf) > crit) <= 0.075)}
    plac[cut]["bar_used"] = max(BONF[cut], plac[cut]["p99_abs_t"]) if not plac[cut]["reject_pass"] else BONF[cut]
checks["T5"] = plac
# re-apply the bar where the placebo raises it (PREREG section 8) and refresh the primary words
for r in res[:5]:
    s2 = r["level2"]
    s2["bar_registered"] = s2["bar"]
    s2["bar"] = plac[r["cut"]]["bar_used"]
    s2["word_after_T5"] = verdict(r["cut"], s2)

json.dump({"configs": res, "checks": checks}, open(os.path.join(OUTD, "results_b.json"), "w"), indent=1, default=str)
open(os.path.join(OUTD, "tables_b.md"), "w").write("Educational only — not financial advice\n\n# KQ-16 analyst B: "
                                                   "full tables (generated by code/analyst_b/b_score.py)\n" + "\n".join(md) + "\n")
print(json.dumps(checks, indent=1))
print("| cut | lots A / B | G | t(G) | I | W | F | t(F) | D | t(D) | V | share ge10 | sess ge10 | word | word after T5 |")
for r in res[:5]:
    s = r["level2"]
    print(f"| {r['cut']} | {s['lots_A']} / {s['lots_B']} | {fmt(s['G'])} | {fmt(s['t_G'],2)} | {fmt(s['I'])} | {fmt(s['W'])} | "
          f"{fmt(s['F'])} | {fmt(s['t_F'],2)} | {fmt(s['D'])} | {fmt(s['t_D'],2)} | {s['V']:.2f} | {s['share_ge10']:.2f} | "
          f"{s['sessions_ge10']} | {s['word']} | {s['word_after_T5']} |")
for r in res[5:]:
    s = r["level2"]
    print(r["n"], r["block"], r["cut"], r["who"], r["window"], f"{s['lots_A']}/{s['lots_B']}", "G", fmt(s["G"]), "tG", fmt(s["t_G"], 2),
          "I", fmt(s["I"]), "F", fmt(s["F"]), "tF", fmt(s["t_F"], 2), "p", round(s["p_F"], 4), "BH(22)", s["bh10_within_B22"],
          "BH(36)", s["bh10_vs_36"])
