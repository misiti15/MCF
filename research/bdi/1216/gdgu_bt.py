"""GDGU-1216 2-year screen (Setup Generator panel), rules frozen in GDGU_PREREG.md (sha256 checked; pushed in 3df199c880
before scoring). Harness = copy of research/bdi/1215/rsfade_bt.py; only the signal mask, side and the descriptive splits
changed. Configs 1. Run with PYTHONPATH=/home/user/MCF (panel data lives there, read-only; the loader never reads the locked
block 2024-11..2025-02); workers 1 (lean: other jobs share the machine). Usage: python gdgu_bt.py. Educational only - not
financial advice."""
import hashlib
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent
assert hashlib.sha256((HERE / "GDGU_PREREG.md").read_bytes()).hexdigest() == (HERE / "GDGU_PREREG.sha256").read_text().split()[0]
from mcf.research.generator import data as GD
BAR = 1.35

def stats(X, p, tag):
    g = X.groupby("date").r.sum(); gm = X.groupby("date").r.mean(); top = g.sort_values(ascending=False)
    dt = float(gm.mean() / (gm.std(ddof=1) / np.sqrt(len(gm)))) if len(gm) > 2 else np.nan
    bshare = top.iloc[0] / g[g > 0].sum() if (g > 0).any() else np.nan
    wob = X[X.date != top.index[0]].r.mean(); wot2 = X[~X.date.isin(top.index[:2])].r.mean()
    mo = X.groupby(X.date.str[:7]).r.mean(); posm = float((mo > 0).mean())
    tr, va = X[X.split == 0], X[X.split == 1]
    ex = {k: float((Y.r - Y.ctl)[np.isfinite(Y.ctl)].mean()) if len(Y) else np.nan for k, Y in (("TRAIN", tr), ("VALID", va))}
    p(f"{tag}: n {len(X)} on {X.date.nunique()} sessions; avg {X.r.mean():+.4f}; win {(X.r > 0).mean():.0%}; day t {dt:+.2f}")
    p(f"  TRAIN n {len(tr)} avg {tr.r.mean():+.4f} | VALID n {len(va)} avg {va.r.mean():+.4f}; excess vs random TRAIN {ex['TRAIN']:+.4f} VALID {ex['VALID']:+.4f}")
    p(f"  w/o best day {wob:+.4f} (best {top.index[0]} {top.iloc[0]:+.2f}R, share {bshare:.0%}); w/o top-2 {wot2:+.4f}; positive months {posm:.0%} ({int((mo > 0).sum())}/{len(mo)})")
    return dict(n=len(X), days=X.date.nunique(), avg=X.r.mean(), dt=dt, tr=tr.r.mean(), va=va.r.mean(), exT=ex["TRAIN"], exV=ex["VALID"],
                wob=wob, wot2=wot2, bshare=bshare, posm=posm)

def main():
    P = GD.load(workers=1)
    assert not any(str(d)[:7] in ("2024-11", "2024-12", "2025-01", "2025-02") for d in P.days)
    out = []
    def p(*a): out.append(" ".join(str(x) for x in a)); print(*a, flush=True)
    a = P.a; tod = a["tod"].astype(np.int32); day = P.day; names = P.sym_names[P.sym_codes]
    spy = names == "SPY"
    sg = pd.Series(a["gap"][spy].astype(float)).groupby(day[spy]).first()
    gapday = np.zeros(P.n_days, bool); gapday[sg.index[sg >= 0.25]] = True
    known = np.zeros(P.n_days, bool); known[sg.index] = True
    p(f"sessions {P.n_days}; SPY gap known {len(sg)}; SPY gap >= +0.25 {int(gapday.sum())}")
    base = ((tod == 950) & (a["adv20"] >= 95e6) & (a["gap"].astype(np.float32) <= -0.75)
            & (a["fromOpen_atr"].astype(np.float32) > 0) & (a["from_pc_atr"].astype(np.float32) < 0)
            & ~np.isin(names, ["SPY", "QQQ", "IWM"]))
    def frame(idx):
        r = a["r_long_holdtr"][idx].astype(float); ok = np.isfinite(r); idx, r = idx[ok], r[ok]
        X = pd.DataFrame({"r": r, "date": P.days[day[idx]], "sym": names[idx], "gap": a["gap"][idx].astype(float),
                          "split": P.split[idx], "reg": P.day_regime[day[idx]]})
        X["ctl"] = P.control("long_holdtr", idx); return X
    ib = np.flatnonzero(base)
    X = frame(ib[gapday[day[ib]]])
    p(f"sessions with a GDGU signal: {X.date.nunique()} of {int(gapday.sum())} gap-up sessions")
    s = stats(X, p, "GDGU long holdtr (SPY gap >= +0.25)")
    p(f"  session regime up {X[X.reg == 2].r.mean():+.4f} (n {(X.reg == 2).sum()}) / flat {X[X.reg == 1].r.mean():+.4f} (n {(X.reg == 1).sum()}) / down {X[X.reg == 0].r.mean():+.4f} (n {(X.reg == 0).sum()})")
    p(f"  stock gap -0.75..-2%: {X[X.gap > -2].r.mean():+.4f} (n {(X.gap > -2).sum()}) / <= -2%: {X[X.gap <= -2].r.mean():+.4f} (n {(X.gap <= -2).sum()})")
    p("  per session (n, sum R): " + "; ".join(f"{d} {int(c)} {v:+.1f}" for d, (c, v) in X.groupby("date").r.agg(["count", "sum"]).iterrows()))
    Y = frame(ib[known[day[ib]] & ~gapday[day[ib]]])
    p("DESCRIPTIVE mechanism check (same stock rule, SPY gap < +0.25):")
    stats(Y, p, "  non-gap-up sessions")
    ok = (s["n"] >= 100 and s["days"] >= 20 and s["avg"] > 0 and s["dt"] >= BAR and s["tr"] > 0 and s["va"] > 0 and s["exT"] > 0
          and s["exV"] > 0 and s["wob"] > 0 and s["wot2"] > 0 and s["bshare"] < 0.5 and s["posm"] >= 0.54)
    near = (not ok) and s["avg"] > 0 and s["va"] > 0 and s["exT"] > 0 and s["exV"] > 0 and s["dt"] >= 1.0
    p(f"GDGU-1216 PASS {ok}; near-miss {near} (configs 1, lineage N 1, BAR90 day t >= {BAR})")
    p("Educational only - not financial advice.")
    (HERE / "gdgu_bt_out.txt").write_text("\n".join(out) + "\n")

if __name__ == "__main__":
    main()
