"""Verifier: gate-open sessions, GATE OFF days, distances, rates from own gates; then compare with T3's tables. Educational only."""
from gates import *; from pop import d as P
L = P[P.type == "lab"].copy(); snapc = {}; R = []; mk = {d: market(d, None) for d in DAYS}; bad = set()
for (s, mod), x in L.groupby(["setup", "module"], sort=False):
    for d in DAYS:
        now = x[x.date == d]; r = now.iloc[0] if len(now) else x.assign(z=(pd.to_datetime(x.date) - pd.Timestamp(d)).abs()).sort_values("z").iloc[0]; t = mk[d][r.account]; g = gate(s, mod, t, d)
        if g is None: continue
        if isinstance(g[0], str): bad.add(g[1]); continue
        lo, hi = win(r.b, mod); w = (t.index >= lo) & (t.index <= hi); T = t.index[w & g[0]]; need = set(re.findall(r"spy_fo|qqq_fo|breadth_open|breadth\b|qqq_vwap|disp_prev", g[1]))
        o = dict(date=d, setup=s, module=mod, account=r.account, seated=len(now) > 0, nosig=bool(r.nosig) if len(now) else None, bars=int(w.sum()), bars_on=len(T), first_on=int(T.min()) if len(T) else 0, win=f"{lo}-{hi}", text=g[1], nan=int(t.loc[w, list(need)].isna().any(axis=1).sum()) if need else 0)
        m = re.match(r"^(breadth_open|breadth|spy_fo|qqq_fo) ([<>])=? (-?[\d.]+)$", g[1])
        if m and w.any(): q = t.loc[w, m[1]]; o.update(col=m[1], op=m[2], short=(float(m[3]) - q.max()) if m[2] == ">" else (q.min() - float(m[3])))
        R.append(o)
R = pd.DataFrame(R); R.to_pickle(W / "gates.pkl"); print("unclassified modules", bad); print("gated setups", R.setup.nunique(), "rows", len(R))
G = pd.concat([pd.read_parquet(S / f"t3/gate_{d}.parquet") for d in DAYS]); print("T3 gated setups", G.setup.nunique(), "only mine", set(R.setup) - set(G.setup), "only theirs", set(G.setup) - set(R.setup))
m = R[R.bars > 0].merge(G[G.bars > 0], on=["date", "setup"], how="outer", suffixes=("", "_t3"), indicator=True); print("rows", m._merge.value_counts().to_dict(), "bars equal", (m.bars == m.bars_t3).mean(), "bars_on equal", (m.bars_on == m.bars_on_t3).sum(), len(m), "open/shut differs", ((m.bars_on > 0) != (m.bars_on_t3 > 0)).sum())
x = m[(m.bars != m.bars_t3) | (m.bars_on != m.bars_on_t3)]; print(x[["date", "setup", "bars", "bars_t3", "bars_on", "bars_on_t3", "text"]].head(40).to_string())
print(m[(m.bars != m.bars_t3) & m.bars_t3.notna()][["date","setup","bars","bars_t3"]].head()); z = m[m.bars_t3.notna()]; dd = z[(z.bars_on > 0) != (z.bars_on_t3 > 0)]; print("OPEN/SHUT DIFF", len(dd)); print(dd[["date", "setup", "seated", "nosig", "bars", "bars_on", "bars_on_t3", "text", "short"]].to_string())
e = z[z.bars_on != z.bars_on_t3]; print("bars_on differs by text", e.groupby("text").size().to_dict()); print("abs diff dist", (e.bars_on - e.bars_on_t3).abs().value_counts().to_dict())
