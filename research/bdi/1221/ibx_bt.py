"""IBX-1221 2-year screen (Setup Generator panel rows), rules frozen in IBX_PREREG.md (sha256 checked; pushed in
40f81c2452 before scoring). Stats = research/bdi/1218/rs950_bt.py (bar day t 3.50 for the ORB lineage); panel built ONE
MONTH AT A TIME with mcf.research.generator.data.build_month. Random control = same-date same-minute mean r_<side>_t1s1
over the month's universe rows. Configs 1. Run with PYTHONPATH=/home/user/MCF (lab frames there, read-only; the builder
refuses the locked block 2024-11..2025-02). Usage: python ibx_bt.py. Educational only - not financial advice."""
import hashlib
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent
assert hashlib.sha256((HERE / "IBX_PREREG.md").read_bytes()).hexdigest() == (HERE / "IBX_PREREG.sha256").read_text().split()[0]
from mcf.research.generator import data as GD
from mcf.research.arena import data as AD
BAR = 3.50
LOCK = ("2024-11", "2024-12", "2025-01", "2025-02")
ETB = set(pd.read_csv(HERE.parents[1] / "movehunt_1209" / "short-etb" / "etb_universe.csv").query("etb_ok == True").symbol.astype(str))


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


def month_rows(m, p):
    assert m not in LOCK
    a = GD.build_month(m, names=["fromOpen_atr", "dist_hod_atr", "dist_lod_atr", "vwap_atr"])
    names = np.asarray(a["sym_names"], dtype=object)[a["sym"]]
    D = pd.DataFrame({"date": a["date"], "tod": a["tod"].astype(int), "sym": names, "adv": a["adv20"].astype(float),
                      "rl": a["r_long_t1s1"].astype(float), "rs": a["r_short_t1s1"].astype(float),
                      "hl": a["r_long_holdtr"].astype(float), "hs": a["r_short_holdtr"].astype(float),
                      "A": a["fromOpen_atr"].astype(float), "dh": a["dist_hod_atr"].astype(float),
                      "dl": a["dist_lod_atr"].astype(float), "vw": a["vwap_atr"].astype(float)})
    del a
    cl = D[np.isfinite(D.rl)].groupby(["date", "tod"]).rl.mean().rename("ctl_l")
    cs = D[np.isfinite(D.rs)].groupby(["date", "tod"]).rs.mean().rename("ctl_s")
    ib = D[D.tod == 1030].copy(); ib["W"] = ib.dh + ib.dl; ib["IBH"] = ib.A + ib.dh; ib["IBL"] = ib.A - ib.dl
    spyq = ib[ib.sym == "SPY"].set_index("date").W.rename("spyW")
    ib = ib[(ib.W <= 0.40) & np.isfinite(ib.W)][["sym", "date", "W", "IBH", "IBL"]]
    E = D[(D.tod >= 1035) & (D.tod <= 1300) & (D.adv >= 95e6) & ~D.sym.isin(["SPY", "QQQ", "IWM"])].merge(ib, on=["sym", "date"])
    up = E.A >= E.IBH + 0.05; dn = E.A <= E.IBL - 0.05
    E = E[up | dn].copy(); E["side"] = np.where(E.A >= E.IBH + 0.05, 1, -1)
    E = E.sort_values(["date", "sym", "tod"]).drop_duplicates(["date", "sym"])          # first break of the stock-day
    E = E[((E.side == 1) & (E.vw > 0)) | ((E.side == -1) & (E.vw < 0) & E.sym.isin(ETB))]
    E = E.sort_values(["date", "tod", "W"]).groupby("date").head(10)
    E = E.join(cl, on=["date", "tod"]).join(cs, on=["date", "tod"]).join(spyq, on="date")
    E["r"] = np.where(E.side == 1, E.rl, E.rs); E["ctl"] = np.where(E.side == 1, E.ctl_l, E.ctl_s)
    E["rh"] = np.where(E.side == 1, E.hl, E.hs)
    E = E[np.isfinite(E.r)]
    p(f"{m}: sessions {D.date.nunique()}; narrow stock-days {len(ib)}; entries {len(E)} (long {(E.side == 1).sum()}, short {(E.side == -1).sum()})")
    return E[["date", "tod", "sym", "side", "W", "r", "rh", "ctl", "spyW"]]


def main():
    out = []
    def p(*a): out.append(" ".join(str(x) for x in a)); print(*a, flush=True)
    ms = [m for m in AD.months("all") if m not in LOCK]
    assert not set(ms) & set(LOCK)
    R = pd.concat([month_rows(m, p) for m in ms], ignore_index=True)
    R["date"] = pd.to_datetime(R.date.astype(str)).dt.strftime("%Y-%m-%d")
    assert not R.date.str[:7].isin(LOCK).any()
    R["split"] = np.where(R.date <= "2025-12-31", 0, 1)
    reg = {str(k): v for k, v in AD.regimes().items()}; R["reg"] = R.date.map(reg)
    p(f"months {len(ms)} ({ms[0]}..{ms[-1]}); locked block not loaded")
    s = stats(R, p, "IBX t1s1 (first break of a <= 0.40-ATR 09:30-10:30 range, 10:35-13:00, VWAP side, ETB shorts)")
    p("DESCRIPTIVE (not part of the pass):")
    for sd, nm in ((1, "long"), (-1, "short")):
        x = R[R.side == sd]; stats(x, p, f"  {nm}")
    for kk in ("up", "flat", "down"):
        x = R[R.reg == kk]; p(f"  session regime {kk} (hindsight): n {len(x)} avg {x.r.mean():+.4f} (long {x[x.side == 1].r.mean():+.4f} / short {x[x.side == -1].r.mean():+.4f})")
    q = R[R.spyW <= 0.40]; nq = R[~(R.spyW <= 0.40)]
    p(f"  quiet sessions (SPY first-hour range <= 0.40 ATR): n {len(q)} on {q.date.nunique()} sessions avg {q.r.mean():+.4f} | other n {len(nq)} avg {nq.r.mean():+.4f}")
    p(f"  holdtr on the same entries: avg {R.rh.mean():+.4f} (long {R[R.side == 1].rh.mean():+.4f} / short {R[R.side == -1].rh.mean():+.4f})")
    ok = (s["n"] >= 100 and s["days"] >= 20 and s["avg"] > 0 and s["dt"] >= BAR and s["tr"] > 0 and s["va"] > 0 and s["exT"] > 0
          and s["exV"] > 0 and s["wob"] > 0 and s["wot2"] > 0 and s["bshare"] < 0.5 and s["posm"] >= 0.54)
    near = (not ok) and s["avg"] > 0 and s["va"] > 0 and s["exT"] > 0 and s["exV"] > 0 and s["dt"] >= 1.35
    p(f"IBX-1221 PASS {ok}; near-miss {near} (configs 1, ORB lineage N ~1,950 -> day t >= {BAR})")
    p("Educational only - not financial advice.")
    (HERE / "ibx_bt_out.txt").write_text("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
