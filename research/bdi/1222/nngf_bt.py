"""NNGF-1222 2-year screen (open lab frames, 2026-05..2026-12-03 = the news table's span), rules frozen in NNGF_PREREG.md
(sha256 checked; pushed in 4c900fae01 before scoring). Engine and costs = research/bdi/upshort_1222/score.py (prod_r t1s1
+ 1.2 bp borrow, same-minute random baseline, SPY 09:50 -> close day types). Configs 1. Locked block never read.
Usage: python nngf_bt.py   (cwd anywhere; reads /home/user/MCF frames read-only). Educational only - not financial advice."""
import hashlib, re, sys
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent; RES = HERE.parents[1]; ROOT = Path("/home/user/MCF")
assert hashlib.sha256((HERE / "NNGF_PREREG.md").read_bytes()).hexdigest() == (HERE / "NNGF_PREREG.sha256").read_text().split()[0]
sys.path.insert(0, str(ROOT))
from mcf.research.gates import prod_r, t_required  # noqa: E402
from research.history2y import lib  # noqa: E402
BAR = t_required(865); BORROW = 1.2e-4
MONTHS = ["2026-05", "2026-06", "2026-07", "2026-08", "2026-09", "2026-10", "2026-11", "2026-12"]
assert not set(MONTHS) & {"2024-11", "2024-12", "2025-01", "2025-02"}
U = pd.read_csv(ROOT / "data" / "universe.csv")
ETF = re.compile(r"ETF|Trust|Fund|ProShares|Direxion|iShares|SPDR|2X|3X|Daily", re.I)
STOCKS = set(U[(U.easy_to_borrow.astype(str) == "True") & ~U.name.fillna("").str.contains(ETF)].symbol) - {"SPY", "QQQ", "IWM"}
NEWS = pd.read_csv(RES / "earnings_cal_1222" / "news_daily.csv.gz")
NEWS = set(map(tuple, NEWS.loc[NEWS.n_news >= 1, ["symbol", "session"]].astype(str).to_numpy()))
CAL = pd.read_csv(RES / "earnings_cal_1222" / "earnings_calendar.csv")
EARN = set(map(tuple, CAL[["symbol", "reaction_date"]].astype(str).to_numpy()))
DLY = lib.daily(); SPYC = DLY[DLY.symbol == "SPY"].set_index(pd.to_datetime(DLY[DLY.symbol == "SPY"].date).dt.strftime("%Y-%m-%d")).close
COLS = ["symbol", "date", "tod", "close", "adv20", "atr_d", "gap", "fromOpen", "vwapDistPct"] + [f"{k}_short_{g}" for g in ("t1s1", "t05s1") for k in ("r", "win")]


def month(m):
    d = lib.load_month(m, COLS); d["date"] = d.date.astype(str)
    assert not d.date.between("2024-11-01", "2025-02-28").any()
    d = d[(d.date >= "2026-05-01") & (d.tod == 950)]
    spy = d[d.symbol == "SPY"].set_index("date")
    d = d[(d.adv20 >= 95e6) & (d.close >= 5) & (d.atr_d > 0) & d.symbol.isin(STOCKS)].copy()
    for g in ("t1s1", "t05s1"):
        r = d[f"r_short_{g}"].to_numpy(float); ok = np.isfinite(r); pr = np.full(len(d), np.nan)
        pr[ok] = prod_r(r[ok], d[f"win_short_{g}"].to_numpy(float)[ok], d.close.to_numpy(float)[ok], d.atr_d.to_numpy(float)[ok], g,
                        tod=d.tod.to_numpy(float)[ok])
        pr[ok] -= BORROW * d.close.to_numpy(float)[ok] / (0.25 * d.atr_d.to_numpy(float)[ok])
        d[f"p_{g}"] = pr; d[f"b_{g}"] = d.groupby("date")[f"p_{g}"].transform("mean")    # same-minute random short (tod 950)
    d["spy_gap"] = d.date.map(spy.gap); d["spy950"] = d.date.map(spy.close)
    d["news"] = [(s, t) in NEWS or (s, t) in EARN for s, t in zip(d.symbol.astype(str), d.date)]
    base = (d.gap >= 3.0) & (d.gap - d.spy_gap >= 2.5) & (d.fromOpen <= 0) & (d.vwapDistPct < 0) & np.isfinite(d.p_t1s1)
    x = d[base].copy(); x["month"] = m
    print(m, "sessions", d.date.nunique(), "base", int(base.sum()), "no-news", int((~x.news).sum()), flush=True)
    return x


def dstat(x, col="p_t1s1", bcol="b_t1s1"):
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


def main():
    out = []
    def p(*a): out.append(" ".join(str(v) for v in a)); print(*a, flush=True)
    X = pd.concat([month(m) for m in MONTHS], ignore_index=True)
    X["spyc"] = X.date.map(SPYC); X["d950"] = (X.spyc / X.spy950 - 1) * 100
    X["day"] = np.select([X.d950 > 0.3, X.d950 < -0.3], ["up", "down"], "flat")
    X["half"] = np.where(X.date < "2026-09-01", "H1", "H2")
    A = X[~X.news]
    p(f"NNGF-1222 (2-year screen, lab frames 2026-05-01..{X.date.max()}, prod_r t1s1 + 1.2 bp borrow; configs 1; bar day t >= {BAR:.2f})")
    s = dstat(A); p(fmt("NO-NEWS (the rule)", s))
    h = {k: dstat(A[A.half == k]) for k in ("H1", "H2")}
    for k in h: p(fmt(f"  {k}", h[k]))
    dts = {k: dstat(A[A.day == k]) for k in ("up", "flat", "down")}
    for k in dts: p(fmt(f"  SPY {k} days", dts[k]))
    U_ = A[A.day == "up"]; ub = U_.groupby("date").p_t1s1.sum().sort_values(ascending=False)
    upwob = U_[U_.date != ub.index[0]].p_t1s1.mean() if len(ub) else np.nan
    p(f"  up days w/o best up day {upwob:+.4f}")
    p("DESCRIPTIVE (not part of the pass):")
    p(fmt("  WITH news (mirror)", dstat(X[X.news])))
    for k in ("up", "flat", "down"): p(fmt(f"    with news, SPY {k}", dstat(X[X.news & (X.day == k)])))
    p(fmt("  news filter off (all)", dstat(X)))
    p(fmt("  NO-NEWS t05s1", dstat(A, "p_t05s1", "b_t05s1")))
    p(f"  sessions with a trade: {A.date.nunique()}; per-session median {A.groupby('date').size().median():.0f}, max {A.groupby('date').size().max()}")
    ok = (s["n"] >= 100 and s["sess"] >= 30 and s["avg"] > 0 and h["H1"]["avg"] > 0 and h["H2"]["avg"] > 0 and s["t"] >= BAR and s["ex"] > 0
          and s["ext"] >= 2 and s["wob"] > 0 and s["wot2"] > 0 and s["bshare"] < 0.5 and dts["up"]["n"] >= 30 and dts["up"]["avg"] > 0 and upwob > 0)
    near = (not ok) and s["avg"] > 0 and h["H1"]["avg"] > 0 and h["H2"]["avg"] > 0 and dts["up"]["avg"] > 0 and s["t"] >= 1.5
    rb = (s["avg"] <= -0.05 and s["t"] <= -2) or (h["H1"]["avg"] < -0.03 and h["H2"]["avg"] < -0.03)
    p(f"NNGF-1222 PASS {ok}; NEAR-MISS {near}; REALLY BAD {rb}")
    p("Educational only - not financial advice.")
    (HERE / "nngf_bt_out.txt").write_text("\n".join(out) + "\n")
    A[["date", "symbol", "gap", "spy_gap", "fromOpen", "p_t1s1", "b_t1s1", "p_t05s1", "day", "half"]].round(4).to_csv(HERE / "nngf_trades.csv", index=False)


if __name__ == "__main__":
    main()
