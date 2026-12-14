"""GUFAIL-1214 2-year screen (Setup Generator panel), rules frozen in GUFAIL_PREREG.md (sha256 checked; pushed in
5b8a4b0d21 before scoring). Configs 1. Run with PYTHONPATH=/home/user/MCF (panel data lives there, read-only; the loader
never reads the locked block 2024-11..2025-02). Run 3 fix: P.split is per row (run 2 indexed it by day, so every trade read TRAIN; verdict unchanged). Column note (run 2, before any result was seen): the panel stores the VWAP distance as `vwap_atr`, not `vwapDistPct`;
"< 0" (close below VWAP) is the same condition. Usage: python gufail_bt.py. Educational only - not financial advice."""
import hashlib
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent
assert hashlib.sha256((HERE / "GUFAIL_PREREG.md").read_bytes()).hexdigest() == (HERE / "GUFAIL_PREREG.sha256").read_text().split()[0]
from mcf.research.generator import data as GD
from mcf.research.generator.screen import first_rows
BAR = 1.35
ETB = HERE.parents[1] / "movehunt_1209" / "short-etb" / "etb_universe.csv"

def main():
    P = GD.load(workers=2)
    assert not any(str(d)[:7] in ("2024-11", "2024-12", "2025-01", "2025-02") for d in P.days)
    out = []
    def p(*a): out.append(" ".join(str(x) for x in a)); print(*a, flush=True)
    a = P.a; tod = a["tod"].astype(np.int32); day = P.day; names = P.sym_names[P.sym_codes]
    spy = names == "SPY"
    # per-day SPY gap and spy_fo at the 09:50 bar (context columns are the same on every row of a minute)
    sg = pd.Series(a["gap"][spy].astype(float)).groupby(day[spy]).first()
    m950 = tod == 950
    f950 = pd.Series(a["spy_fo"][m950].astype(float)).groupby(day[m950]).first()
    p(f"sessions {P.n_days}; SPY gap known {len(sg)}; gap >= +0.25 {int((sg >= 0.25).sum())}; spy_fo@0950 known {len(f950)}")
    gapday = np.zeros(P.n_days, bool); gapday[sg.index[sg >= 0.25]] = True
    ref = np.full(P.n_days, np.nan); ref[f950.index] = f950.values
    etb = set(pd.read_csv(ETB).query("etb_ok == True").symbol.astype(str))
    sfo = a["spy_fo"].astype(np.float32)
    m = ((tod >= 1030) & (tod <= 1400) & gapday[day] & (sfo <= ref[day] - 0.30) & (sfo < 0) & (a["adv20"] >= 95e6)
         & (a["gap"].astype(np.float32) >= 1.0) & (a["fromOpen_atr"].astype(np.float32) <= -0.5) & (a["vwap_atr"].astype(np.float32) < 0))  # panel has no vwapDistPct column: vwap_atr = (close - VWAP)/ATR, same sign = below VWAP
    idx = np.flatnonzero(m)
    idx = idx[np.isin(names[idx], list(etb)) & ~np.isin(names[idx], ["SPY", "QQQ", "IWM"])]
    idx = first_rows(P.sd, idx)
    r = a["r_short_holdtr"][idx].astype(float); ok = np.isfinite(r); idx, r = idx[ok], r[ok]
    X = pd.DataFrame({"r": r, "date": P.days[day[idx]], "sym": names[idx], "tod": tod[idx], "split": P.split[idx], "reg": P.day_regime[day[idx]]})
    X["ctl"] = P.control("short_holdtr", idx)
    qual = [P.days[d] for d in np.flatnonzero(gapday & np.isfinite(ref))]
    p(f"gap-up sessions with a 09:50 bar: {len(qual)}; sessions with a GUFAIL signal: {X.date.nunique()}")
    g = X.groupby("date").r.sum(); gm = X.groupby("date").r.mean(); top = g.sort_values(ascending=False)
    dt = float(gm.mean() / (gm.std(ddof=1) / np.sqrt(len(gm)))) if len(gm) > 2 else np.nan
    bshare = top.iloc[0] / g[g > 0].sum() if (g > 0).any() else np.nan
    wob = X[X.date != top.index[0]].r.mean(); wot2 = X[~X.date.isin(top.index[:2])].r.mean()
    mo = X.groupby(X.date.str[:7]).r.mean(); posm = float((mo > 0).mean())
    tr, va = X[X.split == 0], X[X.split == 1]
    ex = {k: float((Y.r - Y.ctl)[np.isfinite(Y.ctl)].mean()) if len(Y) else np.nan for k, Y in (("TRAIN", tr), ("VALID", va))}
    p(f"GUFAIL short holdtr: n {len(X)} on {X.date.nunique()} sessions; avg {X.r.mean():+.4f}; win {(X.r > 0).mean():.0%}; day t {dt:+.2f}")
    p(f"  TRAIN n {len(tr)} avg {tr.r.mean():+.4f} | VALID n {len(va)} avg {va.r.mean():+.4f}; excess vs random TRAIN {ex['TRAIN']:+.4f} VALID {ex['VALID']:+.4f}")
    p(f"  w/o best day {wob:+.4f} (best {top.index[0]} {top.iloc[0]:+.2f}R, share {bshare:.0%}); w/o top-2 {wot2:+.4f}; positive months {posm:.0%} ({int((mo > 0).sum())}/{len(mo)})")
    p(f"  session regime up {X[X.reg == 2].r.mean():+.4f} (n {(X.reg == 2).sum()}) / flat {X[X.reg == 1].r.mean():+.4f} (n {(X.reg == 1).sum()}) / down {X[X.reg == 0].r.mean():+.4f} (n {(X.reg == 0).sum()})")
    p(f"  entry time: 10:30-11:30 {X[X.tod < 1130].r.mean():+.4f} (n {(X.tod < 1130).sum()}) / 11:30-14:00 {X[X.tod >= 1130].r.mean():+.4f} (n {(X.tod >= 1130).sum()})")
    p("  per session (n, sum R): " + "; ".join(f"{d} {int(c)} {s:+.1f}" for d, (c, s) in X.groupby("date").r.agg(["count", "sum"]).iterrows()))
    ok = (len(X) >= 100 and X.date.nunique() >= 20 and X.r.mean() > 0 and dt >= BAR and tr.r.mean() > 0 and va.r.mean() > 0
          and ex["TRAIN"] > 0 and ex["VALID"] > 0 and wob > 0 and wot2 > 0 and bshare < 0.5 and posm >= 0.54)
    near = (not ok) and X.r.mean() > 0 and va.r.mean() > 0 and ex["TRAIN"] > 0 and ex["VALID"] > 0 and dt >= 1.0
    p(f"GUFAIL-1214 PASS {ok}; near-miss {near} (configs 1, lineage N 1, BAR90 day t >= {BAR})")
    p("Educational only - not financial advice.")
    (HERE / "gufail_bt_out.txt").write_text("\n".join(out) + "\n")

if __name__ == "__main__":
    main()
