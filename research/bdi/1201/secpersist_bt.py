"""SECPERSIST-1201: day-2 sector follow-through (rework of SECDIR-1130). ONE config, rule fixed in
research/bdi/1201/SECPERSIST_PREREG.md (pushed in 74fd2436a9 before this ran); lineage 16, bar 2.35.
Engine: 2-year lab frames (E2 screen), mcf.research.gates.prod_r as in gates.lab_trades (one trade per symbol-day, production costs with the
time-of-day entry multiplier), lab geometry t1s1. Sector map / day-1 lead from research/history2y/data/daily.parquet.
Locked block 2024-11-01..2025-02-28 never read (lib.months() excludes it; asserted).
Usage: python secpersist_bt.py -> secpersist_bt_out.txt next to this file. Educational only - not financial advice."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
import pyarrow.dataset as ds
HERE = Path(__file__).resolve().parent; REPO = HERE.parents[2]
ROOT = Path("/home/user/MCF"); sys.path.insert(0, str(ROOT / "research" / "history2y")); sys.path.insert(0, str(REPO))
import lib  # noqa: E402
from mcf.research.gates import prod_r, t_required  # noqa: E402
SECT = ["XLK", "XLF", "XLE", "XLI", "XLV", "XLY", "XLP", "XLU", "XLB", "XLRE", "XLC", "XBI", "KRE", "SMH", "IGV", "GDX"]
LK = ("2024-11-01", "2025-02-28"); CMIN, L0T, L1T, TOPK, GEOM = 0.30, 0.30, 0.75, 5, "t1s1"
BAR = t_required(16); assert abs(BAR - 2.355) < 0.01
out = []
def p(*a): out.append(" ".join(str(x) for x in a)); print(out[-1], flush=True)

# ---- daily returns, monthly point-in-time sector map, day-1 lead
D = pd.read_parquet(ROOT / "research/history2y/data/daily.parquet", columns=["symbol", "date", "close"])
D["symbol"] = D.symbol.astype(str); D["date"] = pd.to_datetime(D.date)
D = D[~D.date.between(*LK)]
C = D.pivot_table(index="date", columns="symbol", values="close").sort_index()
RET = C.pct_change(fill_method=None)
RET[RET.index.to_series().diff().dt.days.fillna(0).to_numpy() > 7] = np.nan      # no return across the locked gap
def smap(m):
    a = pd.Timestamp(m + "-01"); w = RET[RET.index < a].tail(60)
    if len(w) < 40 or "SPY" not in w: return {}
    w = w.loc[:, w.notna().sum() >= 40]; sp = w["SPY"]; v = sp.var()
    beta = w.apply(lambda c: c.cov(sp) / v); res = w - np.outer(sp.fillna(0), beta.fillna(0))
    E = res[[e for e in SECT if e in res]]
    cz = (res - res.mean()) / res.std(); ez = (E - E.mean()) / E.std()
    cor = (cz.fillna(0).T @ ez.fillna(0)) / (len(w) - 1); best = cor.idxmax(axis=1); bc = cor.max(axis=1)
    return {s: best[s] for s in cor.index if s not in SECT and s != "SPY" and bc[s] >= CMIN}
L1 = (RET[SECT].sub(RET["SPY"], axis=0) * 100).shift(1)          # prior session's sector lead, indexed by day t
L1.index = L1.index.strftime("%Y-%m-%d")

rows = []
for m in lib.months():
    assert m not in lib.LOCKED_MONTHS
    pth = lib.DATA / "frames" / f"month={m}"
    cols = ["symbol", "date", "tod", "close", "fromOpen", "atrPct", "atr_d", "adv20", "volumeRatio",
            "r_long_t1s1", "win_long_t1s1", "r_short_t1s1", "win_short_t1s1"]
    f = ds.dataset(str(pth), format="parquet").to_table(columns=cols, filter=ds.field("tod") == 950).to_pandas()
    f["symbol"] = f.symbol.astype(str); f["date"] = pd.to_datetime(f.date).dt.strftime("%Y-%m-%d")
    assert not f.date.between(*LK).any()
    mp = smap(m)
    fo = f.set_index(["date", "symbol"]).fromOpen
    spy0 = f[f.symbol == "SPY"].set_index("date").fromOpen
    etf0 = f[f.symbol.isin(SECT)].pivot_table(index="date", columns="symbol", values="fromOpen")
    L0 = etf0.sub(spy0, axis=0)
    f["etf"] = f.symbol.map(mp)
    f = f[f.etf.notna() & (f.adv20 >= 95e6) & (f.close >= 5) & (f.atr_d > 0)].copy()
    f["L0"] = [L0.at[d, e] if d in L0.index and e in L0.columns else np.nan for d, e in zip(f.date, f.etf)]
    f["L1"] = [L1.at[d, e] if d in L1.index else np.nan for d, e in zip(f.date, f.etf)]
    f["vol_exp"] = f.atrPct / (f.atr_d / f.close * 100)
    rows.append(f); print(m, len(f), flush=True)
F = pd.concat(rows, ignore_index=True).dropna(subset=["L0", "L1", "vol_exp"])
F["sside"] = np.sign(F.L0)
F["persist"] = ((F.L0 <= -L0T) & (F.L1 <= -L1T)) | ((F.L0 >= L0T) & (F.L1 >= L1T))
F["oneday"] = (F.L0.abs() >= L0T) & ~(np.sign(F.L1) * F.L1.abs() * F.sside >= L1T)       # day-1 lead not on the same side by >= 0.75
F = F[(F.persist | F.oneday) & (np.sign(F.fromOpen) * F.sside >= 0)]
F = F.sort_values(["date", "etf", "vol_exp", "volumeRatio"], ascending=[True, True, False, False])
F["rk"] = F.groupby(["date", "etf", "persist"]).cumcount() + 1
F = F[F.rk <= TOPK].sort_values(["symbol", "date", "tod"]).reset_index(drop=True)

def trades(X):
    """= gates.lab_trades on one row per symbol-day (the 09:50 bar): production R via prod_r with the tod entry multiplier."""
    out_ = []
    for side, sg in (("long", 1), ("short", -1)):
        q = X[X.sside == sg]
        q = q[np.isfinite(q[f"r_{side}_{GEOM}"].to_numpy(float))]
        if len(q) == 0: continue
        r = prod_r(q[f"r_{side}_{GEOM}"].to_numpy(float), q[f"win_{side}_{GEOM}"].to_numpy(float), q.close.to_numpy(float),
                   q.atr_d.to_numpy(float), GEOM, tod=q.tod.to_numpy(float))
        out_.append(pd.DataFrame({"date": q.date.to_numpy(), "symbol": q.symbol.to_numpy(), "etf": q.etf.to_numpy(), "side": side,
                                  "r": r, "gross": q[f"r_{side}_{GEOM}"].to_numpy(float)}))
    T = pd.concat(out_, ignore_index=True)
    assert not T.duplicated(["date", "symbol"]).any()
    T["split"] = np.where(T.date <= "2025-12-31", "TRAIN", np.where(T.date <= "2026-10-05", "VALID", "LATE"))
    return T
def st(x):
    if not len(x): return dict(n=0)
    g = x.groupby("date").r.sum(); mu = x.r.mean()
    se = np.sqrt(((g - x.groupby("date").size() * mu) ** 2).sum()) / len(x)
    b = g.idxmax(); nb = (x.date == b).sum()
    return dict(n=len(x), days=g.size, avg=round(mu, 4), t=round(mu / se, 2) if se > 0 else np.nan,
                wo=round((g.sum() - g[b]) / max(1, len(x) - nb), 4), best_share=round(g[b] / g.sum(), 2) if g.sum() > 0 else np.nan,
                gross=round(x.gross.mean(), 4), win=round((x.r > 0).mean(), 3))
P = trades(F[F.persist]); O = trades(F[F.oneday])
p(f"SECPERSIST-1201 | configs 1 (lineage 16) | bar t {BAR} | candidate rows {len(F)} (persist {int(F.persist.sum())}, one-day {int(F.oneday.sum())})")
R = {}
for nm, T in (("SECPERSIST", P), ("ONE-DAY (control)", O)):
    for sp in ("TRAIN", "VALID", "LATE"):
        s = st(T[T.split == sp]); R[(nm[:4], sp)] = s
        p(f"{nm:18s} {sp:5s} {s}")
    for sd in ("long", "short"):
        p(f"{nm:18s} VALID {sd}: {st(T[(T.split == 'VALID') & (T.side == sd)])}")
V = P[P.split == "VALID"]
if len(V):
    p("SECPERSIST VALID by ETF: " + ", ".join(f"{k} n {int(v['count'])} {v['mean']:+.3f}" for k, v in V.groupby("etf").r.agg(["count", "mean"]).sort_values("mean").iterrows()))
sv, so = R[("SECP", "VALID")], R[("ONE-", "VALID")]
ok = (sv.get("n", 0) > 0 and sv["avg"] > 0 and sv["t"] >= BAR and R[("SECP", "TRAIN")].get("avg", -1) > 0 and sv["wo"] > 0
      and (sv["best_share"] < 0.5 if sv["best_share"] == sv["best_share"] else False) and sv["avg"] - so.get("avg", 0) >= 0.05 and sv["days"] >= 40)
p(f"PASS {bool(ok)} (VALID avg {sv.get('avg')} t {sv.get('t')} >= {BAR}; TRAIN avg {R[('SECP', 'TRAIN')].get('avg')}; VALID w/o best {sv.get('wo')}, "
  f"best share {sv.get('best_share')}; minus ONE-DAY {sv.get('avg', 0) - so.get('avg', 0):+.3f} >= +0.05; VALID days {sv.get('days')} >= 40)")
p("Educational only - not financial advice.")
(HERE / "secpersist_bt_out.txt").write_text("\n".join(out) + "\n")
