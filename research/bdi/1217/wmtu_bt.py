"""WMTU-1217 2-year screen (Setup Generator panel rows), rules frozen in WMTU_PREREG.md (sha256 checked; pushed in
740dbe46d0 before scoring). Stats / pass bar = research/bdi/1216/gdgu_bt.py; the panel is built ONE MONTH AT A TIME with
mcf.research.generator.data.build_month (same rows, costs and outcomes as data.load; the full panel does not fit beside
the replay jobs sharing this machine). Random control = same-date same-minute mean r_long_holdtr over the month's
universe rows (= Panel.control). Configs 1. Run with PYTHONPATH=/home/user/MCF (lab frames live there, read-only; the
builder refuses the locked block 2024-11..2025-02). Usage: python wmtu_bt.py. Educational only - not financial advice."""
import hashlib
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent
assert hashlib.sha256((HERE / "WMTU_PREREG.md").read_bytes()).hexdigest() == (HERE / "WMTU_PREREG.sha256").read_text().split()[0]
from mcf.research.generator import data as GD
from mcf.research.arena import data as AD
BAR = 1.35
LOCK = ("2024-11", "2024-12", "2025-01", "2025-02")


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
    a = GD.build_month(m, names=["fromOpen_atr", "vwap_atr"])
    names = np.asarray(a["sym_names"], dtype=object)[a["sym"]]
    D = pd.DataFrame({"date": a["date"], "tod": a["tod"].astype(int), "sym": names, "adv": a["adv20"].astype(float),
                      "r": a["r_long_holdtr"].astype(float), "fo": a["fromOpen_atr"].astype(float), "vw": a["vwap_atr"].astype(float),
                      "q": a["qqq_fo"].astype(float), "b": a["breadth"].astype(float)})
    del a
    ok = np.isfinite(D.r)
    ctl = D[ok].groupby(["date", "tod"]).r.mean().rename("ctl")
    ctx = D.groupby(["date", "tod"])[["q", "b"]].median().reset_index()
    trig, noturn = {}, []
    for d, c in ctx.groupby("date"):
        c = c.set_index("tod").sort_index()
        if 950 not in c.index or not np.isfinite(c.q.get(950, np.nan)): continue
        mor = c.loc[950:1130]
        if not (c.q[950] <= 0 and mor.q.min() <= -0.50): continue
        runmin = c.loc[950:1330].q.cummin()
        hit = None
        for t in c.loc[1130:1330].index:
            if c.q[t] - runmin[t] >= 0.40 and c.b[t] > 0.5:
                hit = t; break
        if hit is None: noturn.append(d)
        else: trig[d] = hit
    stock = (D.adv >= 95e6) & (D.fo <= -0.30) & (D.vw < 0) & ~D.sym.isin(["SPY", "QQQ", "IWM"]) & ok
    tk = pd.Series(trig, dtype=float)
    X = D[stock & (D.tod == D.date.map(tk))].copy()
    Y = D[stock & D.date.isin(noturn) & (D.tod == 1230)].copy()
    out = []
    for Z, kind in ((X, "turn"), (Y, "noturn")):
        Z = Z.join(ctl, on=["date", "tod"]); Z["kind"] = kind; out.append(Z)
    p(f"{m}: weak mornings {len(trig) + len(noturn)}, turn {len(trig)}, no turn {len(noturn)}; signals {len(X)}, no-turn rows {len(Y)}")
    return pd.concat(out, ignore_index=True)


def main():
    out = []
    def p(*a): out.append(" ".join(str(x) for x in a)); print(*a, flush=True)
    ms = [m for m in AD.months("all") if m not in LOCK]
    assert not set(ms) & set(LOCK)
    R = pd.concat([month_rows(m, p) for m in ms], ignore_index=True)
    R["date"] = pd.to_datetime(R.date.astype(str)).dt.strftime("%Y-%m-%d")
    R["split"] = np.where(R.date <= "2025-12-31", 0, 1)
    reg = {str(k): v for k, v in AD.regimes().items()}; R["reg"] = R.date.map(reg)
    X = R[R.kind == "turn"].copy(); Y = R[R.kind == "noturn"].copy()
    p(f"months {len(ms)} ({ms[0]}..{ms[-1]}); locked block not loaded")
    s = stats(X, p, "WMTU long holdtr (weak morning, midday QQQ turn)")
    for k in ("up", "flat", "down"):
        x = X[X.reg == k]; p(f"  session regime {k}: n {len(x)} avg {x.r.mean():+.4f}")
    e, l = X[X.tod < 1230], X[X.tod >= 1230]
    p(f"  trigger 11:30-12:25 n {len(e)} avg {e.r.mean():+.4f} | 12:30-13:30 n {len(l)} avg {l.r.mean():+.4f}")
    p("  per session (n, sum R, trigger): " + "; ".join(f"{d} {int(c)} {v:+.1f} @{int(t)}" for d, (c, v, t) in X.groupby("date").agg(c=("r", "count"), v=("r", "sum"), t=("tod", "first")).iterrows()))
    p("DESCRIPTIVE mechanism check (same stock rule at 12:30 on weak-morning sessions with NO turn by 13:30):")
    if len(Y): stats(Y, p, "  no-turn sessions")
    p("Parent reference (descriptive): GEN-261020-09 two-year down-day trades -0.087R/trade (WB-U-1217).")
    ok = (s["n"] >= 100 and s["days"] >= 20 and s["avg"] > 0 and s["dt"] >= BAR and s["tr"] > 0 and s["va"] > 0 and s["exT"] > 0
          and s["exV"] > 0 and s["wob"] > 0 and s["wot2"] > 0 and s["bshare"] < 0.5 and s["posm"] >= 0.54)
    near = (not ok) and s["avg"] > 0 and s["va"] > 0 and s["exT"] > 0 and s["exV"] > 0 and s["dt"] >= 1.0
    p(f"WMTU-1217 PASS {ok}; near-miss {near} (configs 1, lineage N 1, BAR90 day t >= {BAR})")
    p("Educational only - not financial advice.")
    (HERE / "wmtu_bt_out.txt").write_text("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
