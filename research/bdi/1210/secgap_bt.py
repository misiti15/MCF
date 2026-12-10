"""SECGAP-1210 2-year backtest (SECGAP-REJECT-SHORT), rules frozen in SECGAP_PREREG.md (sha256 checked; committed 1c757223d4
before scoring). Configs 1. Harness = lab frames + mcf.research.gates.lab_trades (as research/bdi/1209/pmturn_bt.py); sector map =
research/bdi/1130/l20_bt.py method on lib.daily() (locked block excluded). Usage: python research/bdi/1210/secgap_bt.py.
Educational only - not financial advice."""
import hashlib, importlib.util, sys
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent; ROOT = Path("/home/user/MCF"); sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "research" / "history2y"))
assert hashlib.sha256((HERE / "SECGAP_PREREG.md").read_bytes()).hexdigest() == (HERE / "SECGAP_PREREG.sha256").read_text().split()[0]
import lib
from mcf.research.gates import lab_trades, summary
spec = importlib.util.spec_from_file_location("invsh", ROOT / "research/owner1120/inverse/shadow.py"); inv = importlib.util.module_from_spec(spec); spec.loader.exec_module(inv)
SECT = ["XLK", "XLF", "XLE", "XLI", "XLV", "XLY", "XLP", "XLU", "XLB", "XLRE", "XLC", "XBI", "KRE", "SMH", "IGV", "GDX"]
EXCL = set(SECT) | {"SPY", "QQQ", "IWM"}; CMIN = 0.30; RG = -0.75; BAR = 1.50
WT = HERE.parents[2]
ETB = pd.read_csv(WT / "research/movehunt_1209/short-etb/etb_universe.csv"); ETB = set(ETB.loc[ETB.etb_ok.astype(bool), "symbol"])
# ---- daily closes (locked block excluded by lib.daily) -> monthly point-in-time sector map
D = lib.daily()[["symbol", "date", "close"]].copy(); D["symbol"] = D.symbol.astype(str); D["date"] = pd.to_datetime(D.date)
assert not D.date.between(*lib.LOCKED).any()
RET = D.pivot_table(index="date", columns="symbol", values="close").sort_index().pct_change(fill_method=None)
def smap(m):
    a = pd.Timestamp(m + "-01"); w = RET[RET.index < a].tail(60)
    if len(w) < 40 or "SPY" not in w: return {}
    sp = w["SPY"]; v = sp.var(); beta = w.apply(lambda c: c.cov(sp) / v); res = w - np.outer(sp.fillna(0), beta.fillna(0))
    E = res[[e for e in SECT if e in res]]; cz = (res - res.mean()) / res.std(); ez = (E - E.mean()) / E.std()
    cor = (cz.fillna(0).T @ ez.fillna(0)) / (len(w) - 1); best = cor.idxmax(axis=1); bc = cor.max(axis=1)
    return {s: (s if s in SECT else best[s]) for s in cor.index if s in SECT or bc[s] >= CMIN}
# ---- earnings +-4 trading days (pack definition)
E = pd.read_parquet(ROOT / "research/bdi/earnings/data/earnings_yf.parquet"); E["d"] = pd.to_datetime(E.date).dt.strftime("%Y-%m-%d")
dates_all = sorted(D.date.dt.strftime("%Y-%m-%d").unique()); nxt = dict(zip(dates_all[:-1], dates_all[1:])); didx = {d: i for i, d in enumerate(dates_all)}
ev = set()
for s, d, sess in zip(E.symbol, E.d, E.session):
    if sess == "amc":
        if d in nxt: ev.add((s, nxt[d]))
    else: ev.add((s, d))
win4 = set()
for s, d in ev:
    i = didx.get(d)
    if i is not None:
        for k in range(max(0, i - 4), min(len(dates_all), i + 5)): win4.add((s, dates_all[k]))
COLS = ["symbol", "date", "tod", "close", "gap", "fromOpen", "atr_d", "adv20", "r_short_t1s1", "win_short_t1s1"]
A, B, SPY, PEERN = [], [], [], []
ms = lib.months(); assert not set(ms) & set(lib.LOCKED_MONTHS)
for m in ms:
    mp = smap(m)
    if not mp: print(m, "no sector map"); continue
    df = lib.load_month(m, COLS, context=True); df["date"] = df.date.astype(str); df = df[df.date < "2026-12-10"]
    if not len(df): continue
    s = df[df.symbol == "SPY"].sort_values(["date", "tod"]); SPY.append(s.groupby("date").agg(spy_oc=("fromOpen", "last"), spy_gap=("gap", "first")))
    sg = SPY[-1].spy_gap
    d950 = df[df.tod == 950][["symbol", "date", "gap", "fromOpen", "adv20", "close"]].copy()
    d950["rg"] = d950.gap - d950.date.map(sg); d950["etf"] = d950.symbol.map(mp)
    d950["cls"] = d950.symbol.map(lambda x: inv.pclass(x))
    base = d950[(d950.adv20 >= 95e6) & (d950.cls == "stock_etf") & d950.etf.notna() & ~d950.symbol.isin(EXCL)]
    cnt = base[base.rg <= RG].groupby(["date", "etf"]).size()
    d950["peers"] = [int(cnt.get((d, e), 0)) - (1 if r <= RG else 0) if isinstance(e, str) else -1 for d, e, r in zip(d950.date, d950.etf, d950.rg)]
    ok = d950[(d950.adv20 >= 95e6) & (d950.close >= 5) & (d950.cls == "stock_etf") & ~d950.symbol.isin(EXCL) & d950.symbol.isin(ETB)
              & d950.etf.notna() & (d950.rg <= RG) & (d950.fromOpen >= 0.30)
              & ~pd.Series([(a, b) in win4 for a, b in zip(d950.symbol, d950.date)], index=d950.index)]
    df = df.merge(ok[["symbol", "date", "peers", "etf"]], on=["symbol", "date"], how="left")
    trig = (df.peers.notna() & (df.tod >= 955) & (df.tod <= 1100) & (df.fromOpen <= -0.10)).to_numpy()
    a = lab_trades(df, trig & (df.peers >= 3).to_numpy(), "short", "t1s1"); b = lab_trades(df, trig & (df.peers == 0).to_numpy(), "short", "t1s1")
    o = lab_trades(df, trig & df.peers.between(1, 2).to_numpy(), "short", "t1s1")
    for X in (a, b, o):
        X["date"] = X.date.astype(str); X["etf"] = [mp.get(x) for x in X.symbol]
    A.append(a); B.append(b); PEERN.append(o)
    print(m, "map", len(mp), "A", len(a), "B", len(b), "peers1-2", len(o), flush=True); del df
A, B, O = (pd.concat(x, ignore_index=True) for x in (A, B, PEERN)); SPY = pd.concat(SPY)
for X in (A, B, O):
    X["split"] = np.where(X.date <= "2025-12-31", "TRAIN", np.where(X.date <= "2026-10-05", "VALID", "LATE")); X["oc"] = X.date.map(SPY.spy_oc); X["month"] = X.date.str[:7]
out = []
def p(*a): out.append(" ".join(str(x) for x in a)); print(*a)
def dayt(x):
    g = x.groupby("date").r.mean(); return float(g.mean() / (g.std(ddof=1) / np.sqrt(len(g)))) if len(g) > 2 else np.nan
p("== SECGAP-REJECT-SHORT: relative gap-down (<= -0.75 vs SPY) whose 09:50 bounce (>= +0.30) fails below the open 09:55-11:00; ETB shorts, t1s1")
S = summary(A); g = A.groupby("date").r.sum(); bshare = g.max() / g[g > 0].sum() if (g > 0).any() else np.nan
mo = A.groupby("month").r.mean(); posm = (mo > 0).mean(); up, dn = A[A.oc > 0].r.mean(), A[A.oc <= 0].r.mean()
p("A cluster (peers >= 3)", S); p("B lone (peers 0)", summary(B)); p("peers 1-2 (reported)", summary(O))
p(f"A sessions {A.date.nunique()}; best-day share {bshare:.2f}; positive months {posm:.0%} ({(mo > 0).sum()}/{len(mo)}); day t {dayt(A):+.2f}")
g2 = g.sort_values(ascending=False); p(f"A avg R w/o top-2 days {A[~A.date.isin(g2.index[:2])].r.mean():+.4f}")
p(f"A SPY up-close n {int((A.oc > 0).sum())} avg {up:+.4f}; down-close n {int((A.oc <= 0).sum())} avg {dn:+.4f}")
p(f"B SPY up-close avg {B[B.oc > 0].r.mean():+.4f}; down-close avg {B[B.oc <= 0].r.mean():+.4f}")
ex = {}
for sp in ("TRAIN", "VALID", "LATE"):
    x = A[A.split == sp]; c = B[B.split == sp]; ex[sp] = x.r.mean() - c.r.mean() if len(x) and len(c) else np.nan
    p(sp, summary(x) if len(x) else {"n": 0}, f"| B n {len(c)} avg {c.r.mean():+.4f} | A-B {ex[sp]:+.4f}")
p("A by sector: " + "; ".join(f"{k} n{len(v)} {v.r.mean():+.3f}" for k, v in A.groupby("etf")))
p("top days: " + "; ".join(f"{k} {v:+.2f}R" for k, v in g2.head(5).items()))
p("worst days: " + "; ".join(f"{k} {v:+.2f}R" for k, v in g2.tail(3).items()))
tr, va = summary(A[A.split == "TRAIN"]), summary(A[A.split == "VALID"])
ok = (S["n"] >= 100 and S["days"] >= 30 and S["exp_r"] > 0 and dayt(A) >= BAR and posm >= 0.54 and S["ex_best_day"] > 0 and bshare < 0.5
      and up > 0 and dn > 0 and tr.get("exp_r", -1) > 0 and va.get("exp_r", -1) > 0 and ex["TRAIN"] > 0 and ex["VALID"] > 0)
p(f"SECGAP-REJECT-SHORT PASS {ok} (configs 1, lineage N 4, BAR90 t >= {BAR})")
p("Educational only - not financial advice.")
(HERE / "secgap_bt_out.txt").write_text("\n".join(out) + "\n")
