"""BD&I sat 0102 rule-18 rework PEAD-D2S: PEAD day 2 + positive EPS surprise, rules frozen in PREREG.md (sha256 checked;
pushed 927d8f244 before scoring). Harness = research/bdi/sat_1226/rework/rework_bt.py unchanged except (1) the surprise
flag on the reaction day and (2) the random baseline fix: one random window-A bar on EVERY flagged symbol-day (not only
the days the rule fired). 2-year screen, production + TOD costs, locked block never read. Configs 3.
Usage: python pead_d2s_bt.py -> pead_d2s_out.txt, pead_d2s_configs.csv. Educational only - not financial advice."""
import hashlib, sys
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent; WT = HERE.parents[3]
assert hashlib.sha256((HERE / "PREREG.md").read_bytes()).hexdigest() == (HERE / "PREREG.sha256").read_text().split()[0]
sys.path.insert(0, str(WT)); sys.path.insert(0, str(WT / "research/history2y"))
import lib  # noqa: E402
from mcf.research import gates as G  # noqa: E402
from mcf.analytics.robust import day_t  # noqa: E402
lib.DATA = Path("/home/user/MCF/research/history2y/data")  # read-only
NDRAW = 200; rng = np.random.default_rng(20261226)
GEO = "t1s1"; RC, WC = f"r_long_{GEO}", f"win_long_{GEO}"
TB = {"PEAD-D2S": round(max(1.35, 0.9 * G.t_required(17)), 3)}
out, rows = [], []
def p(*a): out.append(" ".join(str(x) for x in a)); print(out[-1], flush=True)

D = lib.daily(); assert not D.date.astype(str).between(*lib.LOCKED).any()
D["date"] = pd.to_datetime(D.date); D = D.sort_values(["symbol", "date"]).reset_index(drop=True)
g = D.groupby("symbol")
D["padv"] = g.adv20.shift(1); D["pclose"] = g.close.shift(1); D["pdate"] = g.date.shift(1)
D["hi20"] = g.high.transform(lambda s: s.shift(1).rolling(20, min_periods=20).max())
D["pdate20"] = g.date.shift(20)
D.loc[(D.date - D.pdate).dt.days > 5, ["padv", "pclose"]] = np.nan
D.loc[(D.date - D.pdate20).dt.days > 40, "hi20"] = np.nan
D["arank"] = D.groupby("date").padv.rank(ascending=False)
D["gapd"] = D.open / D.pclose - 1
D["ret"] = D.close / D.pclose - 1
base0 = (D.pclose >= 5) & (D.arank <= 1000)
base = base0 & D.hi20.notna()
for G_ in (2, 4):
    up = base & (D.gapd >= G_ / 100)
    D[f"brk{G_}"] = up & (D.open > D.hi20); D[f"ctl{G_}"] = up & (D.open <= D.hi20)
# PEAD day 2
E = pd.read_parquet("/home/user/MCF/research/bdi/earnings/data/earnings_yf.parquet", columns=["symbol", "date", "session", "surprise_pct"]).dropna(subset=["date"])
E = E[E.session.isin(["bmo", "dmh", "amc"])].copy(); E["date"] = pd.to_datetime(E.date)
D["ri"] = np.arange(len(D))
# vectorised search per symbol
idx_by_sym = {s: (grp.date.to_numpy(), grp.ri.to_numpy()) for s, grp in D.groupby("symbol")}
rr = []; sv = {}
for r in E.itertuples(index=False):
    t = idx_by_sym.get(r.symbol)
    if t is None:
        continue
    dts, ris = t
    k = np.searchsorted(dts, np.datetime64(r.date), side="left" if r.session in ("bmo", "dmh") else "right")
    if k >= len(dts) or (dts[k] - np.datetime64(r.date)).astype("timedelta64[D]").astype(int) > 5:
        continue
    rr.append(ris[k]); sv[ris[k]] = r.surprise_pct
D["react"] = False; D.loc[np.unique(rr), "react"] = True
D["surp"] = np.nan; D.loc[list(sv), "surp"] = list(sv.values())
g = D.groupby("symbol")
D["prev_react"] = g.react.shift(1).fillna(False).astype(bool)
D["prev_ret"] = g.ret.shift(1); D["prev_surp"] = g.surp.shift(1)
D.loc[(D.date - D.pdate).dt.days > 5, "prev_react"] = False
d2 = base0 & D.prev_react & ~D.react
D["pead8b"] = d2 & (D.prev_ret >= 0.08) & (D.prev_surp > 0)
D["pead4b"] = d2 & (D.prev_ret >= 0.04) & (D.prev_surp > 0)
D["pead8m"] = d2 & (D.prev_ret >= 0.08) & (D.prev_surp <= 0)
D["pead8na"] = d2 & (D.prev_ret >= 0.08) & D.prev_surp.isna()
D["date"] = D.date.dt.strftime("%Y-%m-%d")
FC = ["pead8b", "pead4b", "pead8m", "pead8na"]
keep = D[D[FC].any(axis=1)]
FLAG = keep.set_index(["symbol", "date"])[FC]
SYMS = set(keep.symbol)
p(f"BD&I sat 0102 rework PEAD-D2S | 2-year screen (lab frames + daily bars + gates), production + TOD costs | configs 3 (bar {TB['PEAD-D2S']}, lineage 17) | {GEO} long | locked block not read")
p("   symbol-days: " + " | ".join(f"{c} {int(keep[c].sum())}" for c in FC) + f" | reaction days {int(D.react.sum())}")
cols = ["symbol", "date", "tod", "close", "atr_d", "vwapDistPct", "fromOpen", RC, WC]
FR = []
for mth in lib.months():
    assert mth not in lib.LOCKED_MONTHS
    f = lib.load_month(mth, columns=cols); f["date"] = f.date.astype(str); f["symbol"] = f.symbol.astype(str)
    f = f[f.symbol.isin(SYMS)]
    k = pd.MultiIndex.from_arrays([f.symbol, f.date]); fl = FLAG.reindex(k)
    f = f.assign(**{c: fl[c].astype("boolean").fillna(False).to_numpy(bool) for c in FC})
    f = f[f[FC].any(axis=1)].copy()
    for c in ("close", "atr_d", "vwapDistPct", "fromOpen", RC, WC): f[c] = f[c].astype("float32")
    FR.append(f.reset_index(drop=True))
F = pd.concat(FR, ignore_index=True); del FR
F = F.sort_values(["symbol", "date", "tod"], kind="mergesort").reset_index(drop=True)
assert not F.date.between(*lib.LOCKED).any()
p(f"   frame rows {len(F)}, sessions {F.date.nunique()} ({F.date.min()} .. {F.date.max()})")
REG = lib.regimes(); REG.index = pd.to_datetime(REG.index).strftime("%Y-%m-%d"); REGD = REG.regime.to_dict()
ACC = ((F.vwapDistPct > 0) & (F.fromOpen > 0)).to_numpy()
WIN = {"A": ((F.tod >= 1200) & (F.tod <= 1325)).to_numpy(), "B": ((F.tod >= 1330) & (F.tod <= 1500)).to_numpy()}
W = WIN["A"]
CFG = [("PEAD-D2S", "PEAD-D2S|X8|beat|WA", "pead8b", "pead8m"), ("PEAD-D2S", "PEAD-D2S|X4|beat|WA", "pead4b", "pead8m"), ("PEAD-D2S", "PEAD-D2S|X8|miss|WA (mirror)", "pead8m", "pead8b")]
SPLIT = lambda d: np.where(d <= "2025-12-31", "TRAIN", np.where(d <= "2026-10-05", "VALID", "LATE"))
def stats(X):
    gd = X.groupby("date").r.agg(["sum", "count", "mean"])
    tot = X.r.sum(); best = gd["sum"].idxmax()
    wob = (tot - gd.loc[best, "sum"]) / max(1, len(X) - gd.loc[best, "count"])
    top2 = gd.sort_values("sum", ascending=False).head(2)
    wot2 = (tot - top2["sum"].sum()) / max(1, len(X) - top2["count"].sum())
    share = gd["sum"].max() / tot if tot > 0 else float("nan")
    return dict(n=len(X), days=len(gd), avg=X.r.mean(), dt=day_t(gd["mean"]), wob=wob, wot2=wot2, share=share, tot=tot)
okb = np.isfinite(F[RC].to_numpy(float)) & (F.atr_d.to_numpy(float) > 0)
PR = np.full(len(F), np.nan)
PR[okb] = G.prod_r(F[RC].to_numpy(float)[okb], F[WC].to_numpy(float)[okb], F.close.to_numpy(float)[okb], F.atr_d.to_numpy(float)[okb], GEO, tod=F.tod.to_numpy(float)[okb])
KEY = F.symbol + "|" + F.date
for fam, name, fc, cc in CFG:
    sig = F[fc].to_numpy() & ACC & W; ctrl = F[cc].to_numpy() & ACC & W
    X = G.lab_trades(F, sig, "long", GEO); X["date"] = X.date.astype(str)
    if X.empty:
        p(f"== {name}: no trades"); continue
    s = stats(X)
    p(f"== {name}: n {s['n']} sessions {s['days']} avg {s['avg']:+.3f} day-t {s['dt']:+.2f} w/o best day {s['wob']:+.3f} "
      f"w/o top2 {s['wot2']:+.3f} best-day share {s['share']:.0%} total {s['tot']:+.1f}R")
    X = X.assign(split=SPLIT(X.date), reg=X.date.map(REGD).fillna("?"))
    sp_ = {k: X[X.split == k].r for k in ("TRAIN", "VALID", "LATE")}
    p("   " + " | ".join(f"{k} n {len(v)} avg {v.mean():+.3f}" if len(v) else f"{k} n 0" for k, v in sp_.items()))
    p("   day type: " + " | ".join(f"{k} n {len(v)} ({v.date.nunique()} d) avg {v.r.mean():+.3f}" for k, v in X.groupby("reg")))
    C = G.lab_trades(F, ctrl, "long", GEO); C["date"] = C.date.astype(str); cav = C.r.mean() if len(C) else float("nan")
    p(f"   mirror ({cc}, same entry): n {len(C)} sessions {C.date.nunique()} avg {cav:+.3f}")
    pm = F[fc].to_numpy() & W & np.isfinite(PR)   # FIXED baseline: every flagged symbol-day, a random bar in the same window (no conditioning on the rule firing)
    kv = KEY[pm].to_numpy(); vv = PR[pm]
    _, start, cnt = np.unique(kv, return_index=True, return_counts=True)
    draws = np.array([vv[start + (rng.random(len(start)) * cnt).astype(int)].mean() for _ in range(NDRAW)]); pct = float((draws < X.r.mean()).mean())
    p(f"   random window-A bar on every flagged symbol-day ({len(start)} symbol-days, {NDRAW} draws): mean {draws.mean():+.3f} p90 {np.quantile(draws, .9):+.3f} -> pct {pct:.0%}")
    spm = {k: (v.mean() if len(v) else 1.0) for k, v in sp_.items()}
    ok = (s["dt"] >= TB[fam] and spm["TRAIN"] > 0 and spm["VALID"] > 0 and s["wob"] > 0 and s["wot2"] > 0 and s["share"] < .5
          and pct >= .9 and s["avg"] > (cav if "X8|beat" in name else -0.025) and s["n"] >= 60 and "mirror" not in name)
    deb = (not ok) and s["avg"] > 0 and not (spm["TRAIN"] < 0 and spm["VALID"] < 0)
    rb = (s["avg"] <= -0.05 and s["dt"] <= -2) or all(len(v) and v.mean() < -0.03 for v in sp_.values())
    p(f"   DEBATABLE {deb}; REALLY BAD {rb}")
    p(f"   PASS {name}: {ok}")
    rows.append(dict(config=name, family=fam, n=s["n"], sessions=s["days"], avg=s["avg"], wob=s["wob"], wot2=s["wot2"], day_t=s["dt"], best_share=s["share"],
                     train=spm["TRAIN"] if len(sp_["TRAIN"]) else np.nan, valid=spm["VALID"] if len(sp_["VALID"]) else np.nan, late=sp_["LATE"].mean(),
                     control=cav, random_mean=draws.mean(), random_pct=pct, bar=TB[fam], passed=ok))
p("Educational only - not financial advice.")
pd.DataFrame(rows).round(4).to_csv(HERE / "pead_d2s_configs.csv", index=False)
(HERE / "pead_d2s_out.txt").write_text("\n".join(out) + "\n")
