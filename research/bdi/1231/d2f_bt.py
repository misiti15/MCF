"""D2F-1231 2-year screen (open lab frames, 2024-10 + 2025-03..2026-12-03), rules frozen in D2F_PREREG.md (sha256 checked;
pushed in af90657d2f (merge b1659c3296) before scoring). Engine and costs = research/bdi/1230/qlag_bt.py (prod_r t1s1 with
tod, +1.2 bp borrow on shorts, same-minute random baseline). Configs 3 (D2F-S + M1 + M2). Locked block never read.
Usage: python d2f_bt.py. Educational only - not financial advice."""
import hashlib, re, sys
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent; ROOT = Path("/home/user/MCF")
assert hashlib.sha256((HERE / "D2F_PREREG.md").read_bytes()).hexdigest() == (HERE / "D2F_PREREG.sha256").read_text().split()[0]
sys.path.insert(0, str(ROOT))
from mcf.research.gates import prod_r, t_required  # noqa: E402
from research.history2y import lib  # noqa: E402
FULL = t_required(67); BAR = round(0.9 * FULL, 2); BORROW = 1.2e-4
MONTHS = ["2024-10"] + [f"2025-{m:02d}" for m in range(3, 13)] + [f"2026-{m:02d}" for m in range(1, 13)]
assert not set(MONTHS) & {"2024-11", "2024-12", "2025-01", "2025-02"}
U = pd.read_csv(ROOT / "data" / "universe.csv")
ETF = re.compile(r"ETF|Trust|Fund|ProShares|Direxion|iShares|SPDR|2X|3X|Daily", re.I)
COMMON = set(U[~U.name.fillna("").str.contains(ETF)].symbol) - {"SPY", "QQQ", "IWM"}
ETB = set(U[U.easy_to_borrow.astype(str) == "True"].symbol)
COLS = ["symbol", "date", "tod", "close", "adv20", "atr_d", "fromOpen", "r_short_t1s1", "win_short_t1s1"]


def daily_features():
    d = lib.daily().copy(); d["date"] = d.date.astype(str)
    assert not d.date.between("2024-11-01", "2025-02-28").any()
    d["blk"] = np.where(d.date < "2024-11-01", 0, 1); out = []
    for _, b in d.groupby("blk"):
        ses = {x: i for i, x in enumerate(sorted(b.loc[b.symbol == "SPY", "date"].unique()))}
        b = b[b.date.isin(ses)].sort_values(["symbol", "date"]).copy(); b["i"] = b.date.map(ses); g = b.groupby("symbol")
        b["pc"] = g.close.shift(1); b["tr"] = np.maximum(b.high, b.pc) - np.minimum(b.low, b.pc)
        b["atr_y"] = b.groupby("symbol").tr.transform(lambda s: s.rolling(14).mean().shift(2))   # TR of D-15..D-2
        g = b.groupby("symbol")
        for k in ("high", "close", "open"): b["y" + k] = g[k].shift(1)
        b["pc2"] = g.close.shift(2); b["contig"] = (b.i - g.i.shift(16)) == 16
        out.append(b[b.contig & (b.atr_y > 0)])
    f = pd.concat(out); f["U"] = (f.yhigh - f.pc2) / f.atr_y; f["G"] = (f.yhigh - f.yclose) / (f.yhigh - f.pc2).where(f.yhigh > f.pc2)
    f["ygap"] = (f.yopen / f.pc2 - 1) * 100
    spyc = d[d.symbol == "SPY"].set_index("date").close
    return f[f.U >= 1.5][["symbol", "date", "U", "G", "yhigh", "ygap"]], spyc


F, SPYC = daily_features()


def month(m):
    d = lib.load_month(m, COLS, context=False); d["date"] = d.date.astype(str)
    assert not d.date.between("2024-11-01", "2025-02-28").any()
    spy950 = d[(d.symbol == "SPY") & (d.tod == 950)].set_index("date").close
    d = d[(d.tod >= 950) & (d.tod <= 1030) & (d.adv20 >= 95e6) & (d.close >= 5) & (d.atr_d > 0) & d.symbol.isin(COMMON) & d.symbol.isin(ETB)].copy()
    c, a, tod = d.close.to_numpy(float), d.atr_d.to_numpy(float), d.tod.to_numpy(float)
    r = d.r_short_t1s1.to_numpy(float); ok = np.isfinite(r); pr = np.full(len(d), np.nan)
    pr[ok] = prod_r(r[ok], d.win_short_t1s1.to_numpy(float)[ok], c[ok], a[ok], "t1s1", tod=tod[ok]) - BORROW * c[ok] / (0.25 * a[ok])
    d["p_short"] = pr; d["b_short"] = d.groupby(["date", "tod"]).p_short.transform("mean")   # same-minute random short, same universe
    g = d.merge(F, on=["symbol", "date"], how="inner"); g = g[np.isfinite(g.p_short)]
    g["spy950"] = g.date.map(spy950)
    first = lambda x: x.sort_values(["symbol", "date", "tod"]).drop_duplicates(["symbol", "date"]).assign(month=m)
    retry = (g.fromOpen > 0) & (g.close < g.yhigh)
    out = dict(S=first(g[(g.G >= 0.5) & retry]), M1=first(g[(g.G <= 0.25) & retry]), M2=first(g[(g.G >= 0.5) & (g.fromOpen <= 0)]))
    print(m, "sessions", d.date.nunique(), "thrust symbol-days", g.drop_duplicates(["symbol", "date"]).shape[0], {k: len(v) for k, v in out.items()}, flush=True)
    return out


def dstat(x, col="p_short", bcol="b_short"):
    if len(x) < 3: return dict(n=len(x), sess=x.date.nunique(), avg=x[col].mean() if len(x) else np.nan, t=np.nan, ex=np.nan, ext=np.nan, wob=np.nan, wot2=np.nan, bshare=np.nan)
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
    X["aft"] = (X.date.map(SPYC) / X.spy950 - 1) * 100
    X["dtype"] = np.select([X.aft > 0.3, X.aft < -0.3], ["up", "down"], "flat")
    X["per"] = np.where(X.date < "2025-11-01", "P1", np.where(X.date < "2026-06-01", "P2", "P3")); return X


def main():
    out = []
    def p(*a): out.append(" ".join(str(v) for v in a)); print(*a, flush=True)
    parts = [month(m) for m in MONTHS]
    K = {k: tag(pd.concat([q[k] for q in parts], ignore_index=True)) for k in ("S", "M1", "M2")}
    A = K["S"]
    p(f"D2F-1231 (2-year screen, lab frames {A.date.min()}..{A.date.max()}, prod_r t1s1 with tod + borrow; configs 3; "
      f"lineage 67: full bar {FULL:.2f}, BAR90 day t >= {BAR:.2f})")
    s = dstat(A); p(fmt("D2F-S (the rule: U >= 1.5, G >= 0.5, first 09:50-10:30 bar green and below yesterday's high)", s))
    h = {k: dstat(A[A.per == k]) for k in ("P1", "P2", "P3")}
    for k in h: p(fmt(f"  {k}", h[k]))
    dt = {k: dstat(A[A.dtype == k]) for k in ("up", "flat", "down")}
    for k in dt: p(fmt(f"  SPY {k} 09:50 -> close (reporting)", dt[k]))
    up = A[A.dtype == "up"]; upd = up.groupby("date").p_short.sum().sort_values(ascending=False)
    up_wob = up[up.date != upd.index[0]].p_short.mean() if len(upd) > 1 else np.nan
    p(f"  SPY-up days: avg {dt['up']['avg']:+.4f}, w/o best up day {up_wob:+.4f}, excess {dt['up']['ex']:+.4f}; random short on those bars {up.b_short.mean():+.4f}")
    for nm, x in (("yesterday gap >= +3% (news proxy)", A[A.ygap >= 3]), ("yesterday gap < +3%", A[A.ygap < 3])): p(fmt("  split " + nm, dstat(x)))
    p(f"  per-session median {A.groupby('date').size().median():.0f}, max {A.groupby('date').size().max()}; by entry bar: " + ", ".join(f"{t} n {len(g)} {g.p_short.mean():+.3f}" for t, g in A.groupby("tod")))
    p("DESCRIPTIVE (counted as configs, not part of the pass):")
    st = {}
    for k, nm in (("M1", "M1 held-thrust mirror (U >= 1.5, G <= 0.25, same today rule)"), ("M2", "M2 no-retry mirror (U >= 1.5, G >= 0.5, first 09:50-10:30 bar with fromOpen <= 0)")):
        st[k] = dstat(K[k]); p(fmt("  " + nm, st[k]))
        for q in ("up", "flat", "down"): p(fmt(f"    SPY {q}", dstat(K[k][K[k].dtype == q])))
    d1 = s["avg"] - st["M1"]["avg"]; d2 = s["avg"] - st["M2"]["avg"]
    p(f"  D2F-S minus M1: {d1:+.4f}R per trade; D2F-S minus M2: {d2:+.4f}")
    ok = bool(s["n"] >= 300 and s["sess"] >= 30 and s["avg"] > 0 and all(h[k]["avg"] > 0 for k in h) and s["t"] >= BAR and s["ex"] > 0 and s["ext"] >= 2
              and d1 > 0 and s["wob"] > 0 and s["wot2"] > 0 and s["bshare"] < 0.5 and dt["up"]["ex"] > 0)
    deb = bool((not ok) and s["avg"] > 0 and sum(h[k]["avg"] > 0 for k in h) >= 2 and s["ex"] > 0 and s["ext"] >= 1.0)
    rb = bool((s["avg"] <= -0.05 and s["t"] <= -2) or all(h[k]["avg"] < -0.03 for k in h))
    upt = bool(dt["up"]["avg"] > 0 and up_wob > 0)
    mech = ("TRAPPED SUPPLY" if s["ext"] >= 2 and d1 >= 0.03 and d2 >= 0.03 else "MEAN REVERSION ONLY" if s["ext"] >= 2 and d1 < 0.03 else
            "NONE" if s["ext"] < 1 else "UNCLEAR")
    p(f"D2F-1231 PASS {ok}; DEBATABLE {deb}; REALLY BAD {rb}; UP-DAY tag {'YES' if upt else 'NO'}; MECHANISM {mech}")
    p("Educational only - not financial advice.")
    (HERE / "d2f_bt_out.txt").write_text("\n".join(out) + "\n")
    A[["date", "tod", "symbol", "U", "G", "ygap", "fromOpen", "p_short", "b_short", "dtype", "per"]].round(4).to_csv(HERE / "d2f_trades.csv.gz", index=False)


if __name__ == "__main__":
    main()
