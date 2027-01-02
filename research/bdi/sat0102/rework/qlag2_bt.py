"""BD&I sat 0102 rework QLAG2 (2-year screen, open lab frames 2024-10 + 2025-03..2026-12), rules frozen in PREREG.md (sha256
checked; pushed 927d8f244 before scoring). Engine, universe, costs and baseline = research/bdi/1230/qlag_bt.py unchanged
(prod_r t1s1 with tod, +1.2 bp borrow, same-minute random short); the ONE change is the lag condition (name fromOpen >= 0).
Configs 3 (QLAG2-S + mirrors F, L). Locked block never read. Usage: python qlag2_bt.py. Educational only - not financial advice."""
import hashlib, re, sys
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent; WT = HERE.parents[3]; ROOT = Path("/home/user/MCF")
assert hashlib.sha256((HERE / "PREREG.md").read_bytes()).hexdigest() == (HERE / "PREREG.sha256").read_text().split()[0]
sys.path.insert(0, str(WT))
from mcf.research.gates import prod_r, t_required  # noqa: E402
from mcf.research.arena.indicators import compute  # noqa: E402
from research.history2y import lib  # noqa: E402
lib.DATA = ROOT / "research" / "history2y" / "data"  # read-only
FULL = t_required(3011); BAR = round(0.9 * FULL, 2); BORROW = 1.2e-4
MONTHS = ["2024-10"] + [f"2025-{m:02d}" for m in range(3, 13)] + [f"2026-{m:02d}" for m in range(1, 13)]
assert not set(MONTHS) & {"2024-11", "2024-12", "2025-01", "2025-02"}
U = pd.read_csv(ROOT / "data" / "universe.csv")
ETF = re.compile(r"ETF|Trust|Fund|ProShares|Direxion|iShares|SPDR|2X|3X|Daily", re.I)
COMMON = set(U[~U.name.fillna("").str.contains(ETF)].symbol) - {"SPY", "QQQ", "IWM"}
ETB = set(U[U.easy_to_borrow.astype(str) == "True"].symbol)
DLY = lib.daily(); SPYC = DLY[DLY.symbol == "SPY"].set_index(pd.to_datetime(DLY[DLY.symbol == "SPY"].date).dt.strftime("%Y-%m-%d")).close
COLS = ["symbol", "date", "tod", "close", "high", "low", "gap", "adv20", "atr_d", "fromOpen", "vwapDistPct", "volumeRatio", "r_short_t1s1", "win_short_t1s1"]


def month(m):
    d = lib.load_month(m, COLS, context=True); d["date"] = d.date.astype(str)
    assert not d.date.between("2024-11-01", "2025-02-28").any()
    sdec = d[d.symbol == "SPY"].set_index(["date", "tod"]).close
    d["rvol_day"] = compute(d, names=["rvol_day"], context=False)["rvol_day"].to_numpy(float)
    d = d[(d.tod >= 1030) & (d.tod <= 1200) & (d.adv20 >= 150e6) & (d.close >= 5) & (d.atr_d > 0) & d.symbol.isin(COMMON) & d.symbol.isin(ETB)].copy()
    c, a, tod = d.close.to_numpy(float), d.atr_d.to_numpy(float), d.tod.to_numpy(float)
    r = d.r_short_t1s1.to_numpy(float); ok = np.isfinite(r); pr = np.full(len(d), np.nan)
    pr[ok] = prod_r(r[ok], d.win_short_t1s1.to_numpy(float)[ok], c[ok], a[ok], "t1s1", tod=tod[ok]) - BORROW * c[ok] / (0.25 * a[ok])
    d["p_short"] = pr; d["b_short"] = d.groupby(["date", "tod"]).p_short.transform("mean")   # same-minute random short, same universe
    d["spydec"] = [sdec.get((x, t), np.nan) for x, t in zip(d.date, d.tod)]
    g = d[(d.spy_fo < -0.50) & np.isfinite(d.p_short)]
    first = lambda x: x.sort_values(["symbol", "date", "tod"]).drop_duplicates(["symbol", "date"]).assign(month=m)
    q = np.float32(0.47); quiet = g.rvol_day.astype(np.float32) <= q; lag = g.fromOpen >= 0
    out = dict(S=first(g[quiet & lag]), F=first(g[quiet & ~lag]), L=first(g[lag]))
    print(m, "sessions", d.date.nunique(), "gated sessions", g.date.nunique(), {k: len(v) for k, v in out.items()}, flush=True)
    return out


def dstat(x, col="p_short", bcol="b_short"):
    if len(x) < 3: return dict(n=len(x), sess=x.date.nunique(), avg=x[col].mean() if len(x) else np.nan, t=np.nan, ex=np.nan, ext=np.nan)
    r = x[col]; day = x.groupby("date")[col].agg(["sum", "size"]); mu = r.mean(); n = len(r)
    se = np.sqrt(((day["sum"] - day["size"] * mu) ** 2).sum()) / n
    top = day["sum"].sort_values(ascending=False)
    ex = r - x[bcol]; exd = ex.groupby(x.date).agg(["sum", "size"]); xse = np.sqrt(((exd["sum"] - exd["size"] * ex.mean()) ** 2).sum()) / n
    return dict(n=n, sess=int(len(day)), avg=mu, win=(r > 0).mean(), t=mu / se if se else np.nan, wob=x[x.date != top.index[0]][col].mean(),
                wot2=x[~x.date.isin(top.index[:2])][col].mean(), best=top.index[0], bshare=(top.iloc[0] / r.sum()) if r.sum() > 0 else np.nan,
                ex=ex.mean(), ext=ex.mean() / xse if xse else np.nan)


def fmt(tag, s):
    if s["n"] < 3: return f"{tag}: n {s['n']} (thin) avg {s.get('avg', np.nan):+.4f}"
    return (f"{tag}: n {s['n']} / {s['sess']} sessions, avg {s['avg']:+.4f}, win {s['win']:.0%}, day t {s['t']:+.2f}; w/o best day {s['wob']:+.4f} "
            f"(best {s['best']}, share {s['bshare']:.0%}); w/o top-2 {s['wot2']:+.4f}; excess vs random {s['ex']:+.4f} (t {s['ext']:+.2f})")


def tag(X):
    X["spyc"] = X.date.map(SPYC); X["aft"] = (X.spyc / X.spydec - 1) * 100
    X["after"] = np.select([X.aft > 0.3, X.aft < -0.3], ["up", "down"], "flat")
    X["per"] = np.where(X.date < "2025-11-01", "P1", np.where(X.date < "2026-06-01", "P2", "P3")); return X


def main():
    out = []
    def p(*a): out.append(" ".join(str(v) for v in a)); print(*a, flush=True)
    parts = [month(m) for m in MONTHS]
    K = {k: tag(pd.concat([q[k] for q in parts], ignore_index=True)) for k in ("S", "F", "L")}
    A = K["S"]
    p(f"QLAG2 rework sat 0102 (2-year screen, lab frames {K['L'].date.min()}..{K['L'].date.max()}, prod_r t1s1 with tod + borrow; configs 3; "
      f"lineage 3,011: full bar {FULL:.2f}, BAR90 day t >= {BAR:.2f})")
    s = dstat(A); p(fmt("QLAG2-S (gate + rvol_day <= 0.47 + name fromOpen >= 0)", s))
    h = {k: dstat(A[A.per == k]) for k in ("P1", "P2", "P3")}
    for k in h: p(fmt(f"  {k}", h[k]))
    for k in ("down", "flat", "up"): p(fmt(f"  SPY {k} from the decision bar to the close (hindsight)", dstat(A[A.after == k])))
    p(f"  sessions with a trade: {A.date.nunique()}; per-session median {A.groupby('date').size().median():.0f}, max {A.groupby('date').size().max()}")
    p("DESCRIPTIVE mirrors (counted as configs, not part of the pass):")
    st = {}
    for k, nm in (("F", "QLAG2-F already fell (gate + quiet + fromOpen < 0)"), ("L", "QLAG2-L lag without quiet (gate + fromOpen >= 0, any rvol)")):
        st[k] = dstat(K[k]); p(fmt("  " + nm, st[k]))
        for q in ("P1", "P2", "P3"): p(fmt(f"    {q}", dstat(K[k][K[k].per == q])))
    d1 = s["avg"] - st["F"]["avg"]
    p(f"  QLAG2-S minus F: {d1:+.4f}R per trade; QLAG2-S minus L: {s['avg'] - st['L']['avg']:+.4f}; 12-30 parent QLAG-S was -0.0022 (n 10,964)")
    ok = (s["n"] >= 300 and s["sess"] >= 30 and s["avg"] > 0 and all(h[k]["avg"] > 0 for k in h) and s["t"] >= BAR and s["ex"] > 0 and s["ext"] >= 2
          and d1 > 0 and s["wob"] > 0 and s["wot2"] > 0 and s["bshare"] < 0.5)
    deb = (not ok) and s["avg"] > 0 and sum(h[k]["avg"] > 0 for k in h) >= 2 and s["ex"] > 0 and s["ext"] >= 1.0
    rb = (s["avg"] <= -0.05 and s["t"] <= -2) or all(h[k]["avg"] < -0.03 for k in h)
    p(f"QLAG2-S PASS {ok}; DEBATABLE {deb}; REALLY BAD {rb}")
    p("Educational only - not financial advice.")
    (HERE / "qlag2_out.txt").write_text("\n".join(out) + "\n")
    rows = [dict(config="QLAG2-" + k, **{kk: vv for kk, vv in dstat(K[k]).items()}) for k in ("S", "F", "L")]
    pd.DataFrame(rows).round(4).to_csv(HERE / "qlag2_configs.csv", index=False)


if __name__ == "__main__":
    main()
