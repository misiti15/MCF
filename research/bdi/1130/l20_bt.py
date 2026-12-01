"""swing1130-L20 'losing-sector late short cover' - ONE pre-registered 2-year backtest (BDI 2026-11-30; rule fixed in
research/bdi/swings/hypotheses.jsonl before this script was run; configs = 1, lineage with swing1118-L15 = 2).

Rule: at the 15:00 5-min bar close, every short lot still open (entry tod <= 14:55, own exit xtod > 15:00) whose stock maps
to a LOSING SECTOR is closed at the stock's 15:00 close. Losing sector = mapped ETF %-from-open at 15:00 minus SPY's <= -0.75.
Sector map (point-in-time, monthly): ETF in SECT whose daily residual return (ret - beta x SPY) best correlates with the
stock's residual over the 60 sessions before the month; mapped only if corr >= 0.30; an ETF in SECT maps to itself.
Alt R = -(c1500 - entry) / Ru - 2 x (1c + 1 bp) / Ru (both sides charged). Others keep their own exit (delta 0).
Data: bt_lab1104 uncapped lab lists (production costs in r); entry = frames close at the entry tod; Ru = 0.25 x atr_d x geom
stop (as l15_bt.py); 15:00 closes and fromOpen from the lab frames; daily bars research/history2y/data/daily.parquet.
Locked block 2024-11-01..2025-02-28 never read (lib.months() excludes it; asserted).
Usage: python l20_bt.py -> l20_bt_out.txt next to this file.  Educational only - not financial advice."""
import re, sys
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path("/home/user/MCF"); sys.path.insert(0, str(ROOT / "research" / "history2y"))
import lib  # noqa: E402
BT = ROOT / "research/history2y/data/bt_lab1104"
DN = {"t1s1": 1.0, "t05s1": 1.0, "t1s05": 0.5, "t05s05": 0.5}; THR = -0.75; CMIN = 0.30; BAR = 2.0
SECT = ["XLK", "XLF", "XLE", "XLI", "XLV", "XLY", "XLP", "XLU", "XLB", "XLRE", "XLC", "XBI", "KRE", "SMH", "IGV", "GDX"]
LK = ("2024-11-01", "2025-02-28"); HERE = Path(__file__).resolve().parent
fam = lambda s: re.sub(r"\d.*", "", s).split("-")[0]
PRIM = ("L3-gap-slope-fromopen-FD", "RW3-gapdn-rsi5pop-flowsell-short-FD", "RW5-heat30-flowsell-rsi5pop-gapdn-short-FD")

# ---- point-in-time sector map per month (60 sessions strictly before the month's first day)
D = pd.read_parquet(ROOT / "research/history2y/data/daily.parquet", columns=["symbol", "date", "close"])
D["symbol"] = D.symbol.astype(str); D["date"] = pd.to_datetime(D.date)
RET = D.pivot_table(index="date", columns="symbol", values="close").sort_index().pct_change(fill_method=None)
def smap(m):
    a = pd.Timestamp(m + "-01"); w = RET[RET.index < a].tail(60)
    if len(w) < 40 or "SPY" not in w: return {}
    sp = w["SPY"]; v = sp.var()
    beta = w.apply(lambda c: c.cov(sp) / v)
    res = w - np.outer(sp.fillna(0), beta.fillna(0))
    E = res[[e for e in SECT if e in res]]
    cz = (res - res.mean()) / res.std(); ez = (E - E.mean()) / E.std()
    cor = (cz.fillna(0).T @ ez.fillna(0)) / (len(w) - 1)          # symbols x ETFs
    out = {}
    best = cor.idxmax(axis=1); bc = cor.max(axis=1)
    for s in cor.index:
        if s in SECT: out[s] = s
        elif bc[s] >= CMIN: out[s] = best[s]
    return out

rows = []
for m in lib.months():
    assert m not in lib.LOCKED_MONTHS
    p = BT / f"sig_{m}.parquet"
    if not p.exists(): continue
    T = pd.read_parquet(p); T = T[(T.side == -1) & (T.tod <= 1455) & (T.xtod > 1500)].copy()
    if T.empty: continue
    T["date"] = T.date.astype(str); T["symbol"] = T.symbol.astype(str)
    f = lib.load_month(m, columns=["symbol", "date", "tod", "close", "fromOpen", "atr_d"])
    f["symbol"] = f.symbol.astype(str); f["date"] = f.date.astype(str)
    e = f.rename(columns={"close": "entry"})[["symbol", "date", "tod", "entry", "atr_d"]]
    T = T.merge(e, on=["symbol", "date", "tod"], how="left")
    c15 = f[f.tod == 1500][["symbol", "date", "close", "fromOpen"]].rename(columns={"close": "c", "fromOpen": "fo"})
    T = T.merge(c15, on=["symbol", "date"], how="left")
    spy = c15[c15.symbol == "SPY"].set_index("date").fo
    etf = c15[c15.symbol.isin(SECT)].pivot_table(index="date", columns="symbol", values="fo")
    mp = smap(m); T["etf"] = T.symbol.map(mp)
    T["rel"] = [etf.at[d, x] - spy.get(d, np.nan) if isinstance(x, str) and d in etf.index and x in etf.columns else np.nan
                for d, x in zip(T.date, T.etf)]
    rows.append(T); del f
    print(m, len(T), "mapped", round(T.etf.notna().mean(), 2), flush=True)
T = pd.concat(rows, ignore_index=True)
assert not T.date.between(*LK).any()
n0 = len(T); T = T.dropna(subset=["entry", "atr_d", "c", "r"]); T = T[T.atr_d > 0]
T["Ru"] = 0.25 * T.atr_d * T.geom.map(DN)
T["alt"] = -(T.c - T.entry) / T.Ru - 2 * (0.01 + T.entry * 1e-4) / T.Ru
T["lose"] = T.rel <= THR; T["d"] = T.alt - T.r; T["fam"] = T.setup.map(fam)
T["split"] = np.where(T.date <= "2025-12-31", "TRAIN", np.where(T.date <= "2026-10-05", "VALID", "LATE"))
out = []
def p(*a): out.append(" ".join(str(x) for x in a)); print(out[-1], flush=True)
tt = lambda x: x.mean() / (x.std(ddof=1) / np.sqrt(len(x))) if len(x) > 2 and x.std() > 0 else np.nan
p(f"swing1130-L20 losing-sector late short cover | configs 1 (lineage with L15 = 2) | bar t {BAR} | short lots open at 15:00: {len(T)} "
  f"(dropped {n0-len(T)} without marks); mapped {T.etf.notna().mean():.0%}; in a losing sector {T.lose.mean():.1%}")
res = {}
for lab, X in (("RULE (losing sector at 15:00)", T[T.lose]), ("MIRROR (mapped, not losing; reported only)", T[T.etf.notna() & ~T.lose & T.rel.notna()])):
    p(f"== {lab}")
    for sp in ("TRAIN", "VALID", "LATE"):
        x = X[X.split == sp]; dd = x.groupby("date").d.sum()
        wo = dd.sum() - dd.max() if len(dd) else np.nan
        p(f"  {sp}: lots {len(x)} days {dd.size} | actual {x.r.mean():+.3f}R alt {x.alt.mean():+.3f}R | delta {x.d.sum():+.1f}R "
          f"({x.d.mean():+.3f}/lot) day-t {tt(dd):.2f} | {100*(dd>0).mean() if len(dd) else 0:.0f}% days better | best day "
          f"{dd.idxmax() if len(dd) else '-'} {dd.max() if len(dd) else 0:+.1f}R, w/o best {wo:+.1f}R")
        res[(lab[:4], sp)] = (x.d.sum(), tt(dd), wo, x.d.mean())
R = T[T.lose]; V = R[R.split == "VALID"]
fv = V.groupby("fam").d.agg(["count", "sum", "mean"]); fv = fv[fv["count"] >= 30]
p(f"VALID families (>=30 lots): {int((fv['sum']>0).sum())} better / {int((fv['sum']<=0).sum())} worse: " +
  ", ".join(f"{k} {v['sum']:+.1f}" for k, v in fv.sort_values('sum', ascending=False).iterrows()))
sv = V.groupby("setup").d.agg(["count", "sum"]); sv = sv[sv["count"] >= 20]
p(f"VALID setups (>=20 lots): {int((sv['sum']>0).sum())} better ({sv.loc[sv['sum']>0,'sum'].sum():+.1f}R) / "
  f"{int((sv['sum']<=0).sum())} worse ({sv.loc[sv['sum']<=0,'sum'].sum():+.1f}R); best " +
  ", ".join(f"{k} {v:+.1f}" for k, v in sv['sum'].nlargest(3).items()) + "; worst " +
  ", ".join(f"{k} {v:+.1f}" for k, v in sv['sum'].nsmallest(3).items()))
for s in PRIM:
    x = R[R.setup == s]
    p(f"Primary short {s}: " + "; ".join(f"{sp} n {len(x[x.split==sp])} delta {x[x.split==sp].d.sum():+.1f}R" for sp in ("TRAIN", "VALID", "LATE")))
p("by ETF (VALID, rule lots): " + ", ".join(f"{k} n {int(v['count'])} {v['sum']:+.1f}" for k, v in V.groupby("etf").d.agg(["count", "sum"]).sort_values("sum").iterrows()))
fam_ok = len(fv) > 0 and (fv["sum"] > 0).mean() >= 0.60
mir_ok = res[("RULE", "VALID")][3] > res[("MIRR", "VALID")][3]
ok = res[("RULE", "VALID")][1] >= BAR and res[("RULE", "TRAIN")][0] > 0 and res[("RULE", "VALID")][2] > 0 and fam_ok and mir_ok
p(f"PASS {bool(ok)} (VALID t {res[('RULE','VALID')][1]:.2f} >= {BAR}; TRAIN delta {res[('RULE','TRAIN')][0]:+.1f}; "
  f"VALID w/o best {res[('RULE','VALID')][2]:+.1f}; families >= 60% better {fam_ok}; per lot vs mirror "
  f"{res[('RULE','VALID')][3]:+.3f} vs {res[('MIRR','VALID')][3]:+.3f} {mir_ok})")
p("Educational only - not financial advice.")
(HERE / "l20_bt_out.txt").write_text("\n".join(out) + "\n")
