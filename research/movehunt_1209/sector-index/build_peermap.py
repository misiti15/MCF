"""Peer ETF map for the sector/index family (MH swarm 2026-12-10). For every symbol: the industry/sector ETF whose
daily return, net of SPY, correlates best with the symbol's return net of SPY (residual correlation), plus the beta of
the symbol on that ETF. Estimated on FIT sessions only (2024-10 + 2025-03..08, open history); names with < 60 FIT
sessions use their first 120 open sessions (flagged). The locked block is never read (lib.daily excludes it).
Educational only - not financial advice."""
import sys
import numpy as np, pandas as pd
sys.path.insert(0, "/home/user/MCF/research/history2y")
import lib  # noqa
OUT = sys.argv[1]
ETFS = "XLK XLF XLE XLV XLI XLY XLP XLU XLB XLRE XLC SMH XBI KRE XOP GDX IGV ITB XRT XME IBB KWEB ARKK URA XHB JETS OIH SOXX CIBR COPX GDXJ IBIT".split()
d = lib.daily()
d["date"] = d.date.astype(str)
assert not d.date.between("2024-11-01", "2025-02-28").any()
px = d.pivot(index="date", columns="symbol", values="close").sort_index()
ret = px.pct_change(fill_method=None)
# no return across the locked-block gap (2024-10-31 -> 2025-03-03)
ret.loc[ret.index == "2025-03-03"] = np.nan
res = ret.sub(ret["SPY"], axis=0)
fit = res.index < "2025-09-01"
rows = []
E = [e for e in ETFS if e in res]
for s in res.columns:
    x = res[s]
    win = fit & x.notna().to_numpy()
    flag = "fit"
    if win.sum() < 60:
        nn = np.flatnonzero(x.notna().to_numpy())[:120]
        win = np.zeros(len(x), bool); win[nn] = True; flag = "first120"
    if win.sum() < 40:
        continue
    xs = x[win]
    best, bc = None, -9
    for e in E:
        if e == s:
            continue
        c = xs.corr(res[e][win])
        if np.isfinite(c) and c > bc:
            best, bc = e, c
    if best is None:
        continue
    raw_s, raw_e = ret[s][win], ret[best][win]
    ok = raw_s.notna() & raw_e.notna()
    beta = np.cov(raw_s[ok], raw_e[ok])[0, 1] / raw_e[ok].var() if ok.sum() > 20 else np.nan
    rows.append(dict(symbol=s, peer_etf=best, peer_corr=round(bc, 3), peer_beta=round(beta, 3), n=int(win.sum()), basis=flag))
m = pd.DataFrame(rows)
m.to_csv(OUT, index=False)
print(len(m), m.peer_etf.value_counts().to_string(), m.peer_corr.describe().to_string(), m.basis.value_counts().to_string(), sep="\n")
print(m[m.symbol.isin(["A", "NVDA", "AAPL", "JPM", "XOM", "MRNA", "TSLA", "NEM", "CCJ", "DAL", "HD", "COIN"])].to_string())
