"""RS950-1218 2-year screen (Setup Generator panel rows), rules frozen in RS950_PREREG.md (sha256 checked; pushed in
e3406e5901 before scoring). Stats = research/bdi/1217/wmtu_bt.py (bar day t raised to 1.50 for the t4 lineage); panel
built ONE MONTH AT A TIME with mcf.research.generator.data.build_month (same rows / costs / outcomes as data.load).
Random control = same-date same-minute mean r_long_t1s1 over the month's universe rows. Configs 1 (+ the 09:30-anchor
comparison, descriptive). Run with PYTHONPATH=/home/user/MCF (lab frames there, read-only; the builder refuses the
locked block 2024-11..2025-02). Usage: python rs950_bt.py. Educational only - not financial advice."""
import hashlib, sys
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent
assert hashlib.sha256((HERE / "RS950_PREREG.md").read_bytes()).hexdigest() == (HERE / "RS950_PREREG.sha256").read_text().split()[0]
from mcf.research.generator import data as GD
from mcf.research.arena import data as AD
BAR = 1.50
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


def pick(D, p_spy_col):
    """First qualifying 10:30..11:25 bar per symbol-day, cap 10 per session (time order, ties by RS)."""
    q = D[(D.tod >= 1030) & (D.tod <= 1125) & (D.RS >= 0.50) & (D.RS30 > 0) & (D.vw > 0) & (D[p_spy_col] > 0)
          & (D.adv >= 95e6) & ~D.sym.isin(["SPY", "QQQ", "IWM"]) & np.isfinite(D.r)]
    q = q.sort_values(["date", "sym", "tod"]).drop_duplicates(["date", "sym"])
    q = q.sort_values(["date", "tod", "RS"], ascending=[True, True, False])
    return q.groupby("date").head(10)


def month_rows(m, p):
    assert m not in LOCK
    a = GD.build_month(m, names=["fromOpen_atr", "vwap_atr"])
    names = np.asarray(a["sym_names"], dtype=object)[a["sym"]]
    D = pd.DataFrame({"date": a["date"], "tod": a["tod"].astype(int), "sym": names, "adv": a["adv20"].astype(float),
                      "r": a["r_long_t1s1"].astype(float), "A": a["fromOpen_atr"].astype(float), "vw": a["vwap_atr"].astype(float),
                      "spy_fo": a["spy_fo"].astype(float)})
    del a
    ctl = D[np.isfinite(D.r)].groupby(["date", "tod"]).r.mean().rename("ctl")
    spy = D[D.sym == "SPY"].set_index(["date", "tod"]).A
    nd = D.date.nunique(); sd = spy.index.get_level_values(0).nunique()
    D = D.join(spy.rename("AS"), on=["date", "tod"])
    D = D.sort_values(["sym", "date", "tod"]).reset_index(drop=True)
    k = D.groupby(["sym", "date"])
    a950 = D[D.tod == 950].set_index(["sym", "date"]).A; s950 = D[D.tod == 950].set_index(["sym", "date"]).AS
    D["A950"] = D.join(a950.rename("A950"), on=["sym", "date"]).A950
    D["S950"] = D.join(s950.rename("S950"), on=["sym", "date"]).S950
    # 09:30-anchor (comparison only): A itself is from the open
    D["A_l30"] = k.A.shift(6); D["S_l30"] = k.AS.shift(6)
    same = k.tod.shift(6) == D.tod - 30 - np.where((D.tod % 100) < 30, 40, 0)  # 6 bars back = 30 min on a 5-min grid
    D.loc[~same, ["A_l30", "S_l30"]] = np.nan
    D["RS30"] = (D.A - D.A_l30) - (D.AS - D.S_l30)
    out = []
    # main rule (09:50 anchor)
    E = D.copy(); E["RS"] = (E.A - E.A950) - (E.AS - E.S950); E["spyup"] = E.AS - E.S950
    X = pick(E, "spyup"); X["kind"] = "rs950"
    # comparison (09:30 anchor, SPY above its open)
    E2 = D.copy(); E2["RS"] = E2.A - E2.AS; E2["spyup"] = E2.AS
    Y = pick(E2, "spyup"); Y["kind"] = "rs930"
    for Z in (X, Y):
        Z = Z.join(ctl, on=["date", "tod"]); out.append(Z[["date", "tod", "sym", "r", "ctl", "RS", "spyup", "kind"]])
    p(f"{m}: sessions {nd} (SPY rows {sd}); rs950 {len(X)}, rs930 {len(Y)}")
    return pd.concat(out, ignore_index=True)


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
    X = R[R.kind == "rs950"].copy(); Y = R[R.kind == "rs930"].copy()
    p(f"months {len(ms)} ({ms[0]}..{ms[-1]}); locked block not loaded")
    s = stats(X, p, "RS950 long t1s1 (RS >= 0.5 ATR vs SPY since 09:50, 10:30-11:25, SPY above 09:50)")
    for kk in ("up", "flat", "down"):
        x = X[X.reg == kk]; p(f"  session regime {kk} (hindsight): n {len(x)} avg {x.r.mean():+.4f}")
    lo, hi = X[X.spyup < 0.3], X[X.spyup >= 0.3]
    p(f"  SPY since 09:50 at entry < +0.3 ATR n {len(lo)} avg {lo.r.mean():+.4f} | >= +0.3 ATR n {len(hi)} avg {hi.r.mean():+.4f}")
    p("DESCRIPTIVE comparison, old t4 anchor (09:30 open, SPY above its open):")
    stats(Y, p, "  RS930")
    ok = (s["n"] >= 100 and s["days"] >= 20 and s["avg"] > 0 and s["dt"] >= BAR and s["tr"] > 0 and s["va"] > 0 and s["exT"] > 0
          and s["exV"] > 0 and s["wob"] > 0 and s["wot2"] > 0 and s["bshare"] < 0.5 and s["posm"] >= 0.54)
    near = (not ok) and s["avg"] > 0 and s["va"] > 0 and s["exT"] > 0 and s["exV"] > 0 and s["dt"] >= 1.0
    p(f"RS950-1218 PASS {ok}; near-miss {near} (configs 1, lineage t4 609 earlier configs + 1 holdout look, day t >= {BAR})")
    p("Educational only - not financial advice.")
    (HERE / "rs950_bt_out.txt").write_text("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
