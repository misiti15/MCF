# Educational only — not financial advice
"""KH-15: turns holdout/rows_*.csv (+ holdout/devcheck/rows_*.csv) into the markdown tables of HOLDOUT.md.
Reads result tables only (no data file).  Run: python holdout/make_tables.py > holdout/tables.md"""
import os, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__))


def f(x, d=2, pct=False):
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return "n/a"
    return f"{100 * x:.0f}%" if pct else f"{x:+.{d}f}" if d and not pct else f"{x:,.0f}"


def lv(x, d=2):
    return "" if pd.isna(x) else f"{x:.{d}f}"


print("Educational only — not financial advice\n")
for ln, title in (("B", "Lane B — lift over the member's own state (points of hit rate)"), ("A", "Lane A — tag minute against random same-session minutes (points)"),
                  ("C", "Lane C — coverage, lead time, tradability, the one trade form")):
    T = pd.read_csv(f"{H}/rows_{ln}.csv"); D = pd.read_csv(f"{H}/devcheck/rows_{ln}.csv")
    D = D[D.part == "ALL"].set_index("cell")
    A = T[T.part == "ALL"]; t2 = T[T.part.str.startswith("TIER 2")].set_index("cell"); tl = T[T.part.str.startswith("TIER Live")].set_index("cell")
    print(f"\n### {title}\n")
    print("| cell | n | sessions | avg | w/o best day | w/o top 2 | best-day share (day) | day t | carry t | tagged / control | 2-year history bars: avg (day t, sessions) | Live session bars: avg (day t, sessions) | DEV-score: avg (day t) |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for _, r in A.iterrows():
        if pd.isna(r.get("avg")):
            continue
        d = 3 if str(r.unit).startswith("R") else 2
        def side(S):
            if r.cell not in S.index or pd.isna(S.at[r.cell, "avg"]):
                return "n/a"
            s = S.loc[r.cell]
            return f"{f(s.avg, d)} ({f(s.day_t)}, {int(s.sessions)})"
        dv = f"{f(D.at[r.cell, 'avg'], d)} ({f(D.at[r.cell, 'day_t'])})" if r.cell in D.index and not pd.isna(D.at[r.cell, "avg"]) else "n/a"
        n = f(r.n, 0) if not pd.isna(r.n) else ""
        if "events" in r and not pd.isna(r.events):
            n += f" / {int(r.events):,} ev"
        lev = f"{lv(r.get('tagged_hit_pct'))}% / {lv(r.get('control_hit_pct'))}%" if not pd.isna(r.get("tagged_hit_pct", np.nan)) else ""
        bs = f"{f(r.best_share, pct=True)} ({r.best_day})"
        print(f"| {r.cell} | {n} | {int(r.sessions)} | {f(r.avg, d)} | {f(r.wo_best, d)} | {f(r.wo_top2, d)} | {bs} | {f(r.day_t)} | {f(r.carry_t)} | {lev} | {side(t2)} | {side(tl)} | {dv} |")
    L = A[A.avg.isna()] if "avg" in A else A
    if len(L):
        print("\nLevels (no per-session statistic):\n")
        for part, S in (("HOLDOUT all", L), ("2-year history bars", T[T.part.str.startswith("TIER 2") & T.avg.isna()]), ("Live session bars", T[T.part.str.startswith("TIER Live") & T.avg.isna()]),
                        ("DEV-score", D[D.avg.isna()].reset_index())):
            for _, r in S.iterrows():
                kv = ", ".join(f"{k} {v:,.2f}" for k, v in r.items() if k not in ("lane", "part", "cell", "unit") and isinstance(v, (int, float)) and not pd.isna(v))
                print(f"- {part} — {r.cell}: {kv}")
