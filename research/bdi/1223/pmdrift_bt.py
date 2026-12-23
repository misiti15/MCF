"""PMDRIFT-1223 2-year screen (open lab frames, 2024-10 + 2025-03..2026-12-03), rules frozen in PMDRIFT_PREREG.md (sha256
checked; pushed in 16075ef580 (merge 391d0806b1) before scoring). Engine and costs = research/bdi/1222/nngf_bt.py (prod_r t1s1 with tod, +1.2 bp
borrow on shorts, same-minute random baseline, SPY 09:50 -> close day types). Configs 3 (rule + 2 descriptive mirrors).
Locked block never read. Usage: python pmdrift_bt.py. Educational only - not financial advice."""
import hashlib, re, sys
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent; ROOT = Path("/home/user/MCF")
assert hashlib.sha256((HERE / "PMDRIFT_PREREG.md").read_bytes()).hexdigest() == (HERE / "PMDRIFT_PREREG.sha256").read_text().split()[0]
sys.path.insert(0, str(ROOT))
from mcf.research.gates import prod_r, t_required  # noqa: E402
from research.history2y import lib  # noqa: E402
BAR = t_required(73); BORROW = 1.2e-4
MONTHS = ["2024-10"] + [f"2025-{m:02d}" for m in range(3, 13)] + [f"2026-{m:02d}" for m in range(1, 13)]
assert not set(MONTHS) & {"2024-11", "2024-12", "2025-01", "2025-02"}
U = pd.read_csv(ROOT / "data" / "universe.csv")
ETF = re.compile(r"ETF|Trust|Fund|ProShares|Direxion|iShares|SPDR|2X|3X|Daily", re.I)
COMMON = set(U[~U.name.fillna("").str.contains(ETF)].symbol) - {"SPY", "QQQ", "IWM"}
ETB = set(U[U.easy_to_borrow.astype(str) == "True"].symbol)
DLY = lib.daily(); SPYC = DLY[DLY.symbol == "SPY"].set_index(pd.to_datetime(DLY[DLY.symbol == "SPY"].date).dt.strftime("%Y-%m-%d")).close
COLS = ["symbol", "date", "tod", "close", "adv20", "atr_d", "fromOpen", "vwapDistPct"] + [f"{k}_{s}_t1s1" for s in ("long", "short") for k in ("r", "win")]


def month(m):
    d = lib.load_month(m, COLS); d["date"] = d.date.astype(str)
    assert not d.date.between("2024-11-01", "2025-02-28").any()
    spy = d[d.symbol == "SPY"]; s950 = spy[spy.tod == 950].set_index("date").close; sdec = spy.set_index(["date", "tod"]).close
    d = d[(d.tod >= 1430) & (d.tod <= 1500) & (d.adv20 >= 95e6) & (d.close >= 5) & (d.atr_d > 0) & d.symbol.isin(COMMON)].copy()
    c, a, tod = d.close.to_numpy(float), d.atr_d.to_numpy(float), d.tod.to_numpy(float)
    for s in ("long", "short"):
        r = d[f"r_{s}_t1s1"].to_numpy(float); ok = np.isfinite(r); pr = np.full(len(d), np.nan)
        pr[ok] = prod_r(r[ok], d[f"win_{s}_t1s1"].to_numpy(float)[ok], c[ok], a[ok], "t1s1", tod=tod[ok])
        if s == "short": pr[ok] -= BORROW * c[ok] / (0.25 * a[ok])
        d[f"p_{s}"] = pr; d[f"b_{s}"] = d.groupby(["date", "tod"])[f"p_{s}"].transform("mean")   # same-minute random
    op = d.close / (1 + d.fromOpen / 100); d["mv"] = (d.close - op) / d.atr_d
    d["spy950"] = d.date.map(s950); d["spydec"] = [sdec.get((x, t), np.nan) for x, t in zip(d.date, d.tod)]
    d["etb"] = d.symbol.isin(ETB)
    out = {}
    for k, cond in (("L", (d.mv >= 1.0) & (d.vwapDistPct > 0) & np.isfinite(d.p_long)),
                    ("M1", (d.mv <= -1.0) & (d.vwapDistPct < 0) & d.etb & np.isfinite(d.p_short))):
        x = d[cond].sort_values(["symbol", "date", "tod"]).drop_duplicates(["symbol", "date"]).copy(); x["month"] = m; out[k] = x
    print(m, "sessions", d.date.nunique(), "L", len(out["L"]), "M1", len(out["M1"]), flush=True)
    return out


def dstat(x, col, bcol):
    if len(x) < 3: return dict(n=len(x), sess=x.date.nunique(), avg=x[col].mean() if len(x) else np.nan)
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
    X["spyc"] = X.date.map(SPYC); X["d950"] = (X.spyc / X.spy950 - 1) * 100; X["ddec"] = (X.spydec / X.spy950 - 1) * 100
    X["day"] = np.select([X.d950 > 0.3, X.d950 < -0.3], ["up", "down"], "flat")
    X["now"] = np.select([X.ddec > 0.3, X.ddec < -0.3], ["up", "down"], "flat")
    X["per"] = np.where(X.date < "2025-11-01", "P1", np.where(X.date < "2026-06-01", "P2", "P3")); return X


def main():
    out = []
    def p(*a): out.append(" ".join(str(v) for v in a)); print(*a, flush=True)
    parts = [month(m) for m in MONTHS]
    A = tag(pd.concat([q["L"] for q in parts], ignore_index=True)); M1 = tag(pd.concat([q["M1"] for q in parts], ignore_index=True))
    p(f"PMDRIFT-1223 (2-year screen, lab frames {A.date.min()}..{A.date.max()}, prod_r t1s1 with tod; configs 3; bar day t >= {BAR:.2f})")
    s = dstat(A, "p_long", "b_long"); p(fmt("PMDRIFT-L (the rule)", s))
    h = {k: dstat(A[A.per == k], "p_long", "b_long") for k in ("P1", "P2", "P3")}
    for k in h: p(fmt(f"  {k}", h[k]))
    dts = {k: dstat(A[A.day == k], "p_long", "b_long") for k in ("up", "flat", "down")}
    for k in dts: p(fmt(f"  SPY {k} days (09:50->close, hindsight)", dts[k]))
    for k in ("up", "flat", "down"): p(fmt(f"  SPY {k} at the decision bar (09:50->entry, known)", dstat(A[A.now == k], "p_long", "b_long")))
    U_ = A[A.day == "up"]; ub = U_.groupby("date").p_long.sum().sort_values(ascending=False)
    upwob = U_[U_.date != ub.index[0]].p_long.mean() if len(ub) else np.nan
    p(f"  up days w/o best up day {upwob:+.4f}")
    p(f"  sessions with a trade: {A.date.nunique()}; per-session median {A.groupby('date').size().median():.0f}, max {A.groupby('date').size().max()}")
    p(f"  by entry bar: " + ", ".join(f"{t} n {len(g)} {g.p_long.mean():+.3f}" for t, g in A.groupby("tod")))
    p("DESCRIPTIVE (counted as configs, not part of the pass):")
    p(fmt("  M1 short mirror (<= -1 ATR, below VWAP, ETB)", dstat(M1, "p_short", "b_short")))
    for k in ("up", "flat", "down"): p(fmt(f"    M1 SPY {k} days", dstat(M1[M1.day == k], "p_short", "b_short")))
    F = A[A.symbol.isin(ETB) & np.isfinite(A.p_short)]
    p(fmt("  M2 fade of the PMDRIFT-L entries (short, ETB)", dstat(F, "p_short", "b_short")))
    for k in ("up", "flat", "down"): p(fmt(f"    M2 SPY {k} days", dstat(F[F.day == k], "p_short", "b_short")))
    ok = (s["n"] >= 100 and s["sess"] >= 30 and s["avg"] > 0 and all(h[k]["avg"] > 0 for k in h) and s["t"] >= BAR and s["ex"] > 0
          and s["ext"] >= 2 and s["wob"] > 0 and s["wot2"] > 0 and s["bshare"] < 0.5 and dts["up"]["n"] >= 30 and dts["up"]["avg"] > 0
          and upwob > 0 and dts["flat"]["avg"] > 0)
    near = (not ok) and s["avg"] > 0 and all(h[k]["avg"] > 0 for k in h) and dts["up"]["avg"] > 0 and s["t"] >= 1.5
    rb = (s["avg"] <= -0.05 and s["t"] <= -2) or all(h[k]["avg"] < -0.03 for k in h)
    p(f"PMDRIFT-1223 PASS {ok}; NEAR-MISS {near}; REALLY BAD {rb}")
    p("Educational only - not financial advice.")
    (HERE / "pmdrift_bt_out.txt").write_text("\n".join(out) + "\n")
    A[["date", "tod", "symbol", "mv", "vwapDistPct", "p_long", "b_long", "p_short", "day", "now", "per"]].round(4).to_csv(HERE / "pmdrift_trades.csv.gz", index=False)


if __name__ == "__main__":
    main()
