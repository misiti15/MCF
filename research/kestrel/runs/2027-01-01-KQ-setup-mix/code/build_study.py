"""KQ-16 BUILD step: the study tables for the setup-mix re-read, exactly as registered in PREREG.md (+ Amendment 1).
BUILD ONLY. No average R by bucket, setup or cell is computed or printed here: every number this script prints is a
count, a coverage rate, a breakpoint (a quantile of a lot attribute) or a match rate against an earlier build.
Educational only - not financial advice.

usage (session Python has no pyarrow: PYTHONPATH must hold it):
    PYTHONPATH=$S/pylib python3 <run>/code/build_study.py <outdir of make_lots.py> <packdir> <run folder> <KQ-10 run folder>

inputs  <outdir>/lots.parquet, whatif.parquet   (code/make_lots.py: Live = journal run 1, what-if = run 2)
        <packdir>/1min-YYYY-MM-DD.parquet       (Live-session 1-minute packs; only for the T4 pre-entry range)
        <KQ-10>/data/setup_session.csv          (earlier build, for the match-rate check only)
outputs <outdir>/study_lots.parquet             every column (scratch, not in git)
        <run>/data/study_lots.csv.gz            compact per-lot table, lots counted once (committed)
        <run>/data/w1_whatif_blocks.csv.gz      side table W1: spread-gate what-if blocks to 2026-11-19 (NOT Live)
        <run>/data/breakpoints.json             frozen numbers + the values this build lands on
        <run>/data/coverage_by_session.csv      per session: lots, buckets, pre-entry range coverage
        <run>/data/cut_counts.csv               A / B lot counts for each of the 41 configurations (no R)
        <run>/data/build_study_log.txt          this run's printed counts and checks
"""
import glob, json, math, os, sys
from pathlib import Path
import numpy as np, pandas as pd

OUT, PACK, RUN, KQ10 = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4])
DATA = RUN / "data"; DATA.mkdir(exist_ok=True)
LOG = []


def log(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.append(s)


# ---- frozen by PREREG Amendment A2 (never re-fitted here; the build only checks it lands on them)
C1_BP = (0.8487, 1.6256)            # stop_pct, % of entry: tight <= 0.8487, wide > 1.6256
C3_BP = (0.04782, 0.09724)          # spread_frac: low <= 0.04782, high > 0.09724
PUB_TO, ARENA_FROM, ARENA_PUB_TO = "2026-11-19", "2026-12-02", "2026-12-24"
CORE = ["L3-gap-slope-fromopen-FD", "RW3-gapdn-rsi5pop-flowsell-short-FD", "RW5-heat30-flowsell-rsi5pop-gapdn-short-FD"]
HALF_LAST = {"2026-11-27": 209, "2026-12-24": 209}   # last RTH minute index (09:30 = 0) on the two half-days
WINDOWS = {"PUB-1119": ("2026-10-06", "2026-11-19"), "LATER": ("2026-11-20", "2026-12-31"), "PRE": ("2026-10-06", "2026-12-01"),
           "ARENA": ("2026-12-02", "2026-12-31"), "ARENA-PUB": ("2026-12-02", "2026-12-24"), "FULL": ("2026-10-06", "2026-12-31"),
           "TO-1224": ("2026-10-06", "2026-12-24")}

T = pd.read_parquet(OUT / "lots.parquet")
n_raw = len(T); n_dup = int(T.dup.sum())
U = T[~T.dup].copy().reset_index(drop=True)
U["date"] = U.date.astype(str)
assert not ((U.date >= "2024-11-01") & (U.date <= "2025-02-28")).any()
log(f"Live lots (journal run 1): raw {n_raw}, duplicate key setup|symbol|date|HH:MM dropped {n_dup}, counted once {len(U)}; "
    f"sessions {U.date.nunique()} {U.date.min()}..{U.date.max()}; setups {U.strategy.nunique()}")
log(f"arena {int((U.graveyard == 0).sum())} (before ARENA {int(((U.graveyard == 0) & (U.arena_era == 0)).sum())}, since "
    f"{int(((U.graveyard == 0) & (U.arena_era == 1)).sum())}); Graveyard {int(U.graveyard.sum())}")
for c in ("r", "r_gross", "r_adjb", "stop_pct", "spread_frac", "tide3"):
    log(f"  non-null {c}: {int(U[c].notna().sum())} of {len(U)}")
log(f"entries before 09:50 ET: {int((U.hm < 590).sum())}; entry minute range {int(U.hm.min())}..{int(U.hm.max())}")

# ---- groups fixed before entry
U["tb3"] = np.where(U.hm < 630, "0950-1029", np.where(U.hm < 750, "1030-1229", "1230-close"))

# ---- C1 / C3 thirds from the frozen breakpoints (applied to every lot; the cut's population is chosen by filter)
U["c1_third"] = np.where(U.stop_pct <= C1_BP[0], "tight", np.where(U.stop_pct > C1_BP[1], "wide", "mid"))
U["c3_third"] = np.where(U.spread_frac.isna(), "", np.where(U.spread_frac <= C3_BP[0], "low", np.where(U.spread_frac > C3_BP[1], "high", "mid")))
A = U.graveyard == 0
pub = U.date <= PUB_TO
p1 = U[A & pub & (U.side_lbl == "short")]; q1 = p1.stop_pct.quantile([1 / 3, 2 / 3]).tolist()
p3 = U[A & pub & U.spread_frac.notna()]; q3 = p3.spread_frac.quantile([1 / 3, 2 / 3]).tolist()
sig4 = lambda x: float(f"{x:.4g}")
bp_ok = [sig4(a) == sig4(b) for a, b in zip(q1 + q3, list(C1_BP) + list(C3_BP))]
log(f"C1 breakpoints this build {q1[0]:.6f} / {q1[1]:.6f} on {len(p1)} lots (frozen {C1_BP}); "
    f"C3 {q3[0]:.6f} / {q3[1]:.6f} on {len(p3)} lots (frozen {C3_BP}); equal to 4 significant figures: {bp_ok}")

# ---- C2: the 3 gap-down core setups; account key 'primary' = Testing H (then Primary)
U["c2_core"] = U.strategy.isin(CORE).astype(int)
U["before13"] = (U.hm < 780).astype(int)

# ---- C4: with / against the tide (tide3 from data/spy_days.csv: SPY 09:49 close -> calendar close, +-0.25%)
sh = U.side_lbl == "short"
U["c4_tide"] = np.where(((sh & (U.tide3 == "down")) | (~sh & (U.tide3 == "up"))), "with",
                        np.where(((sh & (U.tide3 == "up")) | (~sh & (U.tide3 == "down"))), "against", "flat"))

# ---- own-setup thirds (A2): inside each setup with >= 30 population lots in the window, rank(method="first") with ties
#      in order of entry time, three equal parts; setups where the variable takes one value are dropped and counted.
def own_thirds(pop_mask, var, lo, hi, name):
    d = U[pop_mask & (U.date >= lo) & (U.date <= hi)].sort_values(["entry_time", "acct", "id"])
    n = d.groupby("strategy")[var].transform("size"); nu = d.groupby("strategy")[var].transform("nunique")
    small = d[n < 30]; one = d[(n >= 30) & (nu < 2)]
    k = d[(n >= 30) & (nu >= 2)]
    rk = k.groupby("strategy")[var].rank(method="first"); m = k.groupby("strategy")[var].transform("size")
    third = np.where(rk <= m / 3, "bot", np.where(rk > 2 * m / 3, "top", "mid"))   # equal parts (sizes differ by <= 1)
    U[name] = ""; U.loc[k.index, name] = third
    log(f"  {name}: population {len(d)} lots / {d.strategy.nunique()} setups; kept {len(k)} lots / {k.strategy.nunique()} setups; "
        f"dropped {len(small)} lots / {small.strategy.nunique()} setups under 30 lots, {len(one)} lots / {one.strategy.nunique()} "
        f"setups with one value; top {int((third == 'top').sum())} mid {int((third == 'mid').sum())} bot {int((third == 'bot').sum())}")


log("own-setup thirds (arena; top = highest value of the variable):")
own_thirds(A & (U.side_lbl == "short"), "stop_pct", *WINDOWS["PUB-1119"], "c1_own_pub")
own_thirds(A & (U.side_lbl == "short"), "stop_pct", *WINDOWS["FULL"], "c1_own_full")
own_thirds(A & U.spread_frac.notna(), "spread_frac", *WINDOWS["PUB-1119"], "c3_own_pub")
own_thirds(A & U.spread_frac.notna(), "spread_frac", *WINDOWS["FULL"], "c3_own_full")

# ---- T4 input: pre-entry Parkinson range / 1R, the KQ-01 analyst_c.py measure_session() definition, unchanged:
#      pk_x = 1.5958 x sqrt(mean per-bar Parkinson variance x 60) over the L = min(60, m_e) one-minute bars before the
#      entry minute (a minute without a bar counts as zero range; needs L >= 15 and at least one bar); pk_rr = pk_x x entry / 1R
U["m_e"] = U.hm - 570
U["pk_x"] = np.nan; U["pre_L"] = 0; U["pre_n"] = 0
packs = {os.path.basename(p)[5:15]: p for p in sorted(glob.glob(os.path.join(PACK, "1min-*.parquet")))}
pack_rows = {}
for day, ls in U.groupby("date"):
    if day not in packs:
        pack_rows[day] = dict(pack_symbols=0, pack_last_min=-1); continue
    b = pd.read_parquet(packs[day], columns=["symbol", "ts", "high", "low"])
    ts = b.ts.dt.tz_convert("America/New_York")
    b = b.assign(m=(ts.dt.hour * 60 + ts.dt.minute - 570).astype(int), symbol=b.symbol.astype(str))
    b = b[(b.m >= 0) & (b.m <= 389)]
    pack_rows[day] = dict(pack_symbols=int(b.symbol.nunique()), pack_last_min=int(b.m.max()) if len(b) else -1,
                          lot_symbols=int(ls.symbol.nunique()), lot_symbols_in_pack=int(ls.symbol.drop_duplicates().isin(set(b.symbol)).sum()))
    g = {s: x for s, x in b[b.symbol.isin(set(ls.symbol))].groupby("symbol")}
    for sym, l2 in ls.groupby("symbol"):
        x = g.get(sym)
        if x is None:
            continue
        H = np.full(390, np.nan); L = np.full(390, np.nan)
        H[x.m.values] = x.high.values; L[x.m.values] = x.low.values
        for i, me in zip(l2.index, l2.m_e.values):
            me = int(me)
            if not 0 <= me <= 389:
                continue
            Lw = min(60, me); U.at[i, "pre_L"] = Lw
            if Lw >= 15:
                h, l = H[me - Lw:me], L[me - Lw:me]; ok = np.isfinite(h); U.at[i, "pre_n"] = int(ok.sum())
                if ok.any():
                    v = np.zeros(Lw); v[ok] = np.log(h[ok] / l[ok]) ** 2 / (4.0 * math.log(2.0))
                    U.at[i, "pk_x"] = 1.5958 * math.sqrt(v.mean() * 60.0)
U["pk_rr"] = U.pk_x * U.entry / (U.entry - U.stop).abs()
# T4 population and thirds (A5.4): arena, 10-06..12-24, pk_rr present; pooled thirds by qcut; own-setup thirds by
# qcut(rank(method="first")) inside setups with >= 30 such lots. "active" = highest third, "quiet" = lowest.
t4 = A & (U.date <= ARENA_PUB_TO) & U.pk_rr.notna()
U["t4_pool"] = ""; U["t4_own"] = ""
lab = ["quiet", "mid", "active"]
U.loc[t4, "t4_pool"] = pd.qcut(U.loc[t4, "pk_rr"], 3, labels=lab).astype(str)
P = U[t4]; cnt = P.groupby("strategy")["id"].transform("size"); Wn = P[cnt >= 30]
U.loc[Wn.index, "t4_own"] = Wn.groupby("strategy")["pk_rr"].transform(lambda s: pd.qcut(s.rank(method="first"), 3, labels=lab).astype(str))
a_to24 = int((A & (U.date <= ARENA_PUB_TO)).sum())
t4_counts = dict(arena_lots_to_1224=a_to24, pooled_lots=int(t4.sum()), own_setups=int(Wn.strategy.nunique()), own_lots=int(len(Wn)))
anch = dict(pooled_lots=31530, own_setups=204, own_lots=30388)
log(f"T4 count anchors (KQ-01: 31,530 pooled lots; 204 setups, 30,388 lots inside): this build {t4_counts}; "
    + "; ".join(f"{k} {t4_counts[k]} vs {v} ({100 * (t4_counts[k] / v - 1):+.2f}%)" for k, v in anch.items()))
am = A & (U.date <= ARENA_PUB_TO)
log(f"  arena lots to 12-24 without pk_rr: {int((am & U.pk_rr.isna()).sum())} = window under 15 minutes {int((am & (U.pre_L < 15)).sum())}"
    f" + no bar in the window {int((am & (U.pre_L >= 15) & U.pk_rr.isna()).sum())}")
full = U.pre_L >= 15
log(f"  pre-entry window minutes with a bar (all lots with a window >= 15 min): {int(U.pre_n[full].sum())} of {int(U.pre_L[full].sum())} "
    f"= {100 * U.pre_n[full].sum() / U.pre_L[full].sum():.2f}%; lots with every minute present {int((U.pre_n[full] == U.pre_L[full]).sum())} of {int(full.sum())}")

# ---- T7 panel anchors + Amendment A1 counts (no R)
core_pub = U[A & (U.acct == "primary") & (U.c2_core == 1) & pub]
t7 = dict(arena_before=int((A & (U.arena_era == 0)).sum()), arena_since_to_1224=int((A & (U.arena_era == 1) & (U.date <= ARENA_PUB_TO)).sum()),
          core_lots=len(core_pub), core_before13=int(core_pub.before13.sum()))
t7_ok = t7 == dict(arena_before=24865, arena_since_to_1224=6966, core_lots=530, core_before13=428)
log(f"T7 panel anchors {t7} -> {'MATCH' if t7_ok else 'MISS'} (registered 24,865 / 6,966 / 530 / 428)")


def flag_stats(d, isA, isB, grp="strategy"):
    """Counts only: lots per side, sessions, groups, groups with >= 10 lots each side, share of A + B lots in them, V."""
    d = d[isA | isB]; f = isA[d.index].astype(int)
    if not len(d):
        return dict(lots_A=0, lots_B=0)
    g = pd.DataFrame({"g": d[grp].values, "f": f.values, "date": d.date.values})
    tot = g.f.var(ddof=0); gm = g.groupby("g").f.transform("mean")
    V = 1 - ((gm - g.f.mean()) ** 2).mean() / tot if tot > 0 else np.nan
    c = g.groupby("g").f.agg(["sum", "count"]); c["nB"] = c["count"] - c["sum"]
    ok = c[(c["sum"] >= 10) & (c.nB >= 10)].index; ov = c[(c["sum"] >= 1) & (c.nB >= 1)].index; k = g[g.g.isin(ok)]
    return dict(lots_A=int(f.sum()), lots_B=int((1 - f).sum()), sessions=int(g.date.nunique()),
                sessions_A=int(g[g.f == 1].date.nunique()), sessions_B=int(g[g.f == 0].date.nunique()), setups=len(c),
                setups_overlap=len(ov), setups_ge10_each=len(ok), lot_share_ge10=round(len(k) / len(g), 4),
                sessions_ge10=int(k.date.nunique()), V=round(float(V), 4))


def win(name):
    lo, hi = WINDOWS[name]; return (U.date >= lo) & (U.date <= hi)


G = U.graveyard == 1
short = U.side_lbl == "short"; quote = U.spread_frac.notna()
H = U.acct == "primary"; core = U.c2_core == 1
c1A, c1B = U.c1_third == "wide", U.c1_third == "tight"
c3A, c3B = U.c3_third == "low", U.c3_third == "high"
c4A, c4B = U.c4_tide == "with", U.c4_tide == "against"
c5A, c5B = U.arena_era == 1, U.arena_era == 0
c2A, c2B = U.before13 == 1, U.before13 == 0
ownAB = lambda col: (U[col] == "top", U[col] == "bot")
# (block, cut, population label, window, mask, A, B, R view)
CFG = [("primary", "C1", "arena short lots", "PUB-1119", A & short, c1A, c1B, "r"),
       ("primary", "C2", "3 core setups, Testing H", "PUB-1119", A & H & core, c2A, c2B, "r"),
       ("primary", "C3", "arena lots with a quote", "PUB-1119", A & quote, c3A, c3B, "r"),
       ("primary", "C4", "arena lots, up and down days", "ARENA-PUB", A, c4A, c4B, "r"),
       ("primary", "C5", "arena lots", "TO-1224", A, c5A, c5B, "r")]
for w in ("LATER", "PRE", "ARENA", "FULL"):
    CFG.append(("secondary window", "C1", "arena short lots", w, A & short, c1A, c1B, "r"))
CFG += [("secondary window", "C2", "3 core setups, Testing H", "FULL", A & H & core, c2A, c2B, "r"),
        ("secondary window", "C2", "3 core setups, all arena accounts", "FULL", A & core, c2A, c2B, "r"),
        ("secondary window", "C2", "3 core setups, Testing H", "ARENA", A & H & core, c2A, c2B, "r")]
for w in ("LATER", "PRE", "ARENA", "FULL"):
    CFG.append(("secondary window", "C3", "arena lots with a quote", w, A & quote, c3A, c3B, "r"))
CFG += [("secondary window", "C4", "arena lots, up and down days", "ARENA", A, c4A, c4B, "r"),
        ("secondary window", "C4", "arena lots, up and down days", "PRE", A, c4A, c4B, "r"),
        ("secondary window", "C5", "arena lots", "FULL", A, c5A, c5B, "r")]
for cut, pop, m, a, b, w1, w2 in [("C1", "arena short lots", A & short, c1A, c1B, "PUB-1119", "FULL"),
                                  ("C2", "3 core setups, Testing H", A & H & core, c2A, c2B, "PUB-1119", "FULL"),
                                  ("C3", "arena lots with a quote", A & quote, c3A, c3B, "PUB-1119", "FULL"),
                                  ("C4", "arena lots, up and down days", A, c4A, c4B, "ARENA-PUB", "ARENA"),
                                  ("C5", "arena lots", A, c5A, c5B, "TO-1224", "FULL")]:
    CFG += [("market-adjusted", cut, pop, w1, m, a, b, "r_adjb"), ("market-adjusted", cut, pop, w2, m, a, b, "r_adjb")]
CFG += [("own-setup thirds", "C1", "arena short lots, setups >= 30", "PUB-1119", A & short, *ownAB("c1_own_pub"), "r"),
        ("own-setup thirds", "C1", "arena short lots, setups >= 30", "FULL", A & short, *ownAB("c1_own_full"), "r"),
        ("own-setup thirds", "C3", "arena lots with a quote, setups >= 30", "PUB-1119", A & quote, *ownAB("c3_own_pub"), "r"),
        ("own-setup thirds", "C3", "arena lots with a quote, setups >= 30", "FULL", A & quote, *ownAB("c3_own_full"), "r"),
        ("graveyard", "C1", "Graveyard short lots", "FULL", G & short, c1A, c1B, "r"),
        ("graveyard", "C3", "Graveyard lots with a quote", "FULL", G & quote, c3A, c3B, "r"),
        ("graveyard", "C4", "Graveyard lots, up and down days", "FULL", G, c4A, c4B, "r"),
        ("graveyard", "C5", "Graveyard lots", "FULL", G, c5A, c5B, "r"),
        ("graveyard", "C1", "Graveyard short lots", "PUB-1119", G & short, c1A, c1B, "r"),
        ("graveyard", "C3", "Graveyard lots with a quote", "PUB-1119", G & quote, c3A, c3B, "r")]
# own-setup thirds: A = the bucket the standing claim favours (C1 wide = top third of stop_pct; C3 low = bottom third)
rows = []
for i, (blk, cut, pop, w, m, a, b, rv) in enumerate(CFG, 1):
    if blk == "own-setup thirds" and cut == "C3":
        a, b = b, a
    d = U[m & win(w)]
    st = flag_stats(d, a[d.index], b[d.index])
    rows.append(dict(n=i, block=blk, cut=cut, population=pop, window=w, dates="..".join(WINDOWS[w]), r_view=rv,
                     lots_population=len(d), lots_outside_gap=len(d) - st["lots_A"] - st["lots_B"], **st))

# ---- side table W1 (What-if vs Live, two sources; outside the Live table and every verdict count)
W = pd.read_parquet(OUT / "whatif.parquet")
sp = W[W.why_class.str.startswith("spread is", na=False) & (W.date <= PUB_TO)].copy()
assert not ((sp.date >= "2024-11-01") & (sp.date <= "2025-02-28")).any()
et = pd.to_datetime(sp.entry_time, utc=True, format="mixed").dt.tz_convert("America/New_York")
sp["hm"] = et.dt.hour * 60 + et.dt.minute
sp["tb3"] = np.where(sp.hm < 630, "0950-1029", np.where(sp.hm < 750, "1030-1229", "1230-close"))
sp["k"] = sp.strategy + "|" + sp.symbol + "|" + sp.date + "|" + et.dt.strftime("%H:%M")
sp["graveyard"] = (sp.acct == "graveyard").astype(int)
sp["spread_pct_of_stop"] = pd.to_numeric(sp.why.str.extract(r"spread is ([0-9.]+)%")[0], errors="coerce")
sp["side_lbl"] = np.where(sp.side > 0, "long", "short")
sp["r_gross_check"] = np.sign(sp.side) * (sp.exit - sp.entry) / (sp.entry - sp.stop).abs()
sp["dup_all"] = sp.duplicated("k")                                  # first row in account order kept, all accounts
ar = sp[sp.graveyard == 0]; sp["dup_arena"] = False; sp.loc[ar.index, "dup_arena"] = ar.duplicated("k")
prim = sp[sp.acct == "primary"]
log(f"W1 what-if spread-gate blocks to {PUB_TO} (run 2, NOT Live): rows {len(sp)} (arena {int((sp.graveyard == 0).sum())}, Graveyard "
    f"{int(sp.graveyard.sum())}); Testing H {len(prim)} rows, {int((~prim.duplicated('k')).sum())} counted once (published 132); "
    f"arena counted once {int(((sp.graveyard == 0) & ~sp.dup_arena).sum())}; entries before 09:50 {int((sp.hm < 590).sum())}; "
    f"what-if r_multiple equals sign x (exit - entry) / stop distance within 0.001R on "
    f"{100 * ((sp.r_multiple - sp.r_gross_check).abs() < 1e-3).mean():.1f}% of rows")
for nm, bm, lm in [("Testing H", sp.acct == "primary", A & H & pub), ("all arena accounts", (sp.graveyard == 0) & ~sp.dup_arena, A & pub)]:
    b = sp[bm & ~sp.duplicated("k")] if nm == "Testing H" else sp[bm]
    t = U[lm]; nb = b.groupby("strategy").size(); nt = t.groupby("strategy").size()
    ok = [s for s in nb.index if nb[s] >= 5 and nt.get(s, 0) >= 10]
    rows.append(dict(n=len(rows) + 1, block="side table W1 (What-if vs Live)", cut="W1", population=nm, window="PUB-1119",
                     dates="..".join(WINDOWS["PUB-1119"]), r_view="what-if r_multiple vs Live r_gross (both before costs)",
                     lots_population=len(b) + len(t), lots_outside_gap=0, lots_A=len(t), lots_B=len(b),
                     sessions=int(pd.concat([b.date, t.date]).nunique()), sessions_A=int(t.date.nunique()), sessions_B=int(b.date.nunique()),
                     setups=int(len(set(nb.index) | set(nt.index))), setups_overlap=int(len(set(nb.index) & set(nt.index))),
                     setups_ge10_each=len(ok), lot_share_ge10=round((nb[ok].sum() + nt[ok].sum()) / (len(b) + len(t)), 4)))
CC = pd.DataFrame(rows); CC.to_csv(DATA / "cut_counts.csv", index=False)
log(f"configurations written to cut_counts.csv: {len(CC)} (registered 41) by block {CC.block.value_counts(sort=False).to_dict()}")
log("primary cuts, counts only (lots A / B, sessions, setups, setups >= 10 each side, lot share in them, V):")
a1 = {"C1": (2910, 2911, 33, 112, 29), "C2": (428, 102, 25, 3, 3), "C3": (6132, 6131, 33, 213, 96), "C4": (3788, 1713, 12, 185, 26),
      "C5": (6966, 24865, 57, 306, 85)}
a1_ok = True
for r in CC[CC.block == "primary"].itertuples():
    got = (r.lots_A, r.lots_B, r.sessions, r.setups, r.setups_ge10_each); a1_ok &= got == a1[r.cut]
    log(f"  {r.cut} {r.window}: {r.lots_A} / {r.lots_B}, {r.sessions} sessions ({r.sessions_A} A, {r.sessions_B} B), {r.setups} setups, "
        f"{r.setups_ge10_each} with >= 10 each, {r.lot_share_ge10:.0%}, V {r.V:.2f} -> {'matches' if got == a1[r.cut] else 'DIFFERS FROM'} Amendment A1")

# ---- match rate against the earlier KQ-10 build (its committed setup x session table; integrity check, not a read-out)
K = pd.read_csv(KQ10 / "data/setup_session.csv")[["date", "setup", "n_lots", "sum_r", "n_lots_arena", "sum_r_arena", "sum_r_adjb"]]
M = U.groupby(["date", "strategy"]).agg(n=("r", "size"), s=("r", "sum"), sa=("r_adjb", "sum")).reset_index().rename(columns={"strategy": "setup"})
J = K.merge(M, on=["date", "setup"], how="outer", indicator=True)
both = J[J._merge == "both"]
m_n = (both.n_lots == both.n).mean(); m_r = ((both.sum_r - both.s).abs() < 5e-4).mean(); m_a = ((both.sum_r_adjb - both.sa).abs() < 5e-4).mean()
log(f"match vs KQ-10 setup_session.csv: rows KQ-10 {len(K)}, this build {len(M)}, in both {len(both)}, only one side {int((J._merge != 'both').sum())}; "
    f"lot count equal {100 * m_n:.2f}%, summed R after LR8 costs equal (within 0.0005R) {100 * m_r:.2f}%, summed market-adjusted R equal {100 * m_a:.2f}%")

# ---- coverage by session
U["has_pk"] = U.pk_rr.notna().astype(int)
cov = U.groupby("date").agg(
    lots=("r", "size"), arena=("graveyard", lambda x: int((x == 0).sum())), graveyard=("graveyard", "sum"), setups=("strategy", "nunique"),
    short=("side_lbl", lambda x: int((x == "short").sum())), no_quote=("spread_frac", lambda x: int(x.isna().sum())),
    tb_0950_1029=("tb3", lambda x: int((x == "0950-1029").sum())), tb_1030_1229=("tb3", lambda x: int((x == "1030-1229").sum())),
    tb_1230_close=("tb3", lambda x: int((x == "1230-close").sum())), from_1300=("before13", lambda x: int((x == 0).sum())),
    c1_tight=("c1_third", lambda x: int((x == "tight").sum())), c1_wide=("c1_third", lambda x: int((x == "wide").sum())),
    c3_low=("c3_third", lambda x: int((x == "low").sum())), c3_high=("c3_third", lambda x: int((x == "high").sum())),
    core_lots_testing_h=("c2_core", "sum"), pre_window_ge15=("pre_L", lambda x: int((x >= 15).sum())), pk_rr_present=("has_pk", "sum"),
    pre_minutes=("pre_L", "sum"), pre_minutes_with_bar=("pre_n", "sum"), tide3=("tide3", "first"), arena_era=("arena_era", "first")).reset_index()
cov["core_lots_testing_h"] = cov.date.map(U[H & core].groupby("date").size()).fillna(0).astype(int)
cov["no_r_adjb"] = cov.date.map(U[U.r_adjb.isna()].groupby("date").size()).fillna(0).astype(int)
pr = pd.DataFrame.from_dict(pack_rows, orient="index").reset_index().rename(columns={"index": "date"})
cov = cov.merge(pr, on="date", how="left")
cov["pk_share_of_window_lots"] = (cov.pk_rr_present / cov.pre_window_ge15.where(cov.pre_window_ge15 > 0)).round(4)
cov["half_day"] = cov.date.isin(HALF_LAST).astype(int)
cov.to_csv(DATA / "coverage_by_session.csv", index=False)
low = cov[cov.pk_share_of_window_lots < 0.99]
log(f"coverage_by_session.csv: {len(cov)} sessions; sessions where under 99% of lots with a >= 15-minute window have a pre-entry range: "
    f"{[(r.date, r.pk_rr_present, r.pre_window_ge15) for r in low.itertuples()]}")

# ---- outputs
U.drop(columns=["has_pk"]).to_parquet(OUT / "study_lots.parquet")
keep = ["acct", "id", "strategy", "symbol", "date", "hm", "tb3", "side_lbl", "graveyard", "arena_era", "tide3", "r", "r_gross", "r_adjb",
        "stop_pct", "spread_frac", "c1_third", "c3_third", "c2_core", "before13", "c4_tide", "c1_own_pub", "c1_own_full", "c3_own_pub",
        "c3_own_full", "pk_rr", "pre_L", "pre_n", "t4_pool", "t4_own"]
C = U[keep].copy()
for c, d in (("r", 5), ("r_gross", 5), ("r_adjb", 5), ("stop_pct", 5), ("spread_frac", 6), ("pk_rr", 5)):
    C[c] = C[c].round(d)
C.to_csv(DATA / "study_lots.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})
wk = ["acct", "id", "strategy", "symbol", "date", "hm", "tb3", "side_lbl", "graveyard", "spread_pct_of_stop", "r_multiple", "exit_reason",
      "dup_all", "dup_arena"]
sp[wk].round({"r_multiple": 5}).to_csv(DATA / "w1_whatif_blocks.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})
json.dump(dict(frozen=dict(c1_stop_pct=C1_BP, c3_spread_frac=C3_BP), this_build=dict(c1_stop_pct=q1, c1_lots=len(p1), c3_spread_frac=q3,
               c3_lots=len(p3)), equal_to_4_sig_figs=bp_ok, t4_count_anchors=dict(registered=anch, this_build=t4_counts), t7=t7, t7_match=t7_ok,
               a1_counts_match=bool(a1_ok), core_setups=CORE, time_buckets={"0950-1029": "hm < 630", "1030-1229": "630 <= hm < 750",
               "1230-close": "hm >= 750"}, windows=WINDOWS), open(DATA / "breakpoints.json", "w"), indent=1)
for f in ("study_lots.csv.gz", "w1_whatif_blocks.csv.gz", "cut_counts.csv", "coverage_by_session.csv", "breakpoints.json"):
    log(f"wrote data/{f} {os.path.getsize(DATA / f):,} bytes")
log(f"wrote {OUT / 'study_lots.parquet'} {os.path.getsize(OUT / 'study_lots.parquet'):,} bytes, {len(U)} rows, {U.shape[1] - 1} columns")
(DATA / "build_study_log.txt").write_text("Educational only - not financial advice. KQ-16 build log: counts, coverage and match rates only "
                                           "(Live = journal run 1 after LR8 costs; what-if = run 2, a different source).\n" + "\n".join(LOG) + "\n")
