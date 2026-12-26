"""B15 plan-critic audit of lots.pkl from raw bars: alignment, beta, scale, matching. No outcome average on ARENA rows.
Educational only - not financial advice."""
import os
from pathlib import Path
import numpy as np, pandas as pd
import lib15
S = Path(os.environ["B15"]); x = lib15.load(False); NY = "America/New_York"
print("sides", x.groupby(["arena", "side"]).split_ok.agg(["size", "sum"]).to_string())
print("missing split by reason: has_bars False", int((~x.has_bars.astype(bool)).sum()), "total", int((~x.split_ok).sum()))
p = x[(~x.arena) & x.split_ok]; al = {k: [] for k in range(-3, 4)}; ax = {k: [] for k in range(-3, 4)}; rows = []; ch = []; tr = []
for d in sorted(p.date.unique())[::4]:
    y = p[p.date == d]; b = pd.read_parquet(S / f"bars/1min-{d}.parquet"); b = b[b.symbol.isin(set(y.symbol) | {"SPY"})]; t = b.ts.dt.tz_convert(NY); b["m"] = t.dt.hour * 60 + t.dt.minute - 570; b = b[(b.m >= 0) & (b.m < 390)]
    C = b.pivot(index="m", columns="symbol", values="close").reindex(range(390)); H = b.pivot(index="m", columns="symbol", values="high").reindex(range(390)); L = b.pivot(index="m", columns="symbol", values="low").reindex(range(390)); F = C.ffill()
    h = pd.read_parquet(S / f"bars/1day-{d}.parquet"); h["d"] = h.ts.dt.tz_convert(NY).dt.strftime("%Y-%m-%d"); hd = sorted(h.d.unique()); prior = [q for q in hd if q < d]
    W = h[h.d < d].pivot_table(index="d", columns="symbol", values="close").iloc[-40:]; rt = W[sorted(set(y.symbol) | {"SPY"})].pct_change(fill_method=None)
    jumps = (rt.abs() > .6).sum(); ch.append((d, len(hd), prior[-1], hd[-1], len(prior), int((jumps > 0).sum())))
    for r in y.itertuples():
        me, mx = int(r.es // 60), int(r.xs // 60)
        for k in al:
            for (m, px, o) in ((me, r.entry, al), (mx, r.exit, ax)):
                q = m - 1 + k
                if 0 <= q < 390: o[k].append(abs(F[r.symbol].iloc[q] / px - 1) * r.entry / r.D)
        inb = lambda m, px: bool(L[r.symbol].get(m, np.nan) * .9995 <= px <= H[r.symbol].get(m, np.nan) * 1.0005) if 0 <= m < 390 else None
        tr.append((r.exit_reason, inb(me, r.entry), inb(mx, r.exit)))
    for r in y.sample(6, random_state=15).itertuples():
        me, mx = int(r.es // 60), int(r.xs // 60)
        if me < 1 or r.copies > 1: continue
        o, sp, z = F[r.symbol], F.SPY, rt[[r.symbol, "SPY"]].dropna(); be = z.cov().iloc[0, 1] / z.SPY.var(); ro = o[mx - 1] / o[me - 1] - 1; rs = sp[mx - 1] / sp[me - 1] - 1; w = r.side * r.entry / r.D
        rows.append((d, r.symbol, r.side, round(be, 3), round(r.beta, 3), round(abs(ro - r.ret_own) * 1e4, 4), round(abs(rs - r.ret_spy) * 1e4, 4), round(abs(w * be * rs - r.market), 4), round(abs(r.gross - r.side * (r.exit - r.entry) / r.D), 6)))
print("abs gap (R) entry fill / exit fill to bar close at offset k minutes (0 = build)"); print(pd.DataFrame({"entry": {k: np.nanmean(np.minimum(v, 5)) for k, v in al.items()}, "exit": {k: np.nanmean(np.minimum(v, 5)) for k, v in ax.items()}}).round(4).to_string())
print("daily pack: date, sessions, last prior, last in file, n prior, traded names with a >60% daily jump"); [print(*c) for c in ch]
R = pd.DataFrame(rows, columns="date sym side beta_mine beta_build own_bp spy_bp mkt_R gross_R".split()); print(R.to_string()); R.to_csv(lib15.RES / "a0_audit_lots.csv", index=False)
T = pd.DataFrame(tr, columns=["why", "ein", "xin"]); print("fill price inside its minute's bar range"); print(T.groupby("why")[["ein", "xin"]].agg(["mean", "size"]).to_string())
v = p; print("scale check entry vs D/atr", v.D_atr.quantile([.001, .01, .5, .99, .999]).round(3).tolist(), "beta", v.beta.quantile([.001, .01, .5, .99, .999]).round(2).tolist(), "atrp", v.atrp.quantile([.01, .5, .99]).round(4).tolist(), "far>2 share", (v.far > 2).mean())
print("PRE abs largest parts"); print(v[["r", "gross", "market", "group", "pick", "fill", "cost"]].abs().quantile([.5, .99, .999, 1]).round(2).to_string()); print(v.loc[v[["market", "group", "pick", "fill", "cost"]].abs().max(axis=1).nlargest(12).index, ["date", "symbol", "side", "entry", "stop", "exit", "exit_reason", "es", "xs", "beta", "far", "market", "group", "pick", "fill", "cost", "r"]].round(3).to_string())
print("same-minute entry/exit share PRE", ((v.es // 60) == (v["xs"] // 60)).mean()); print("PRE long fill part by exit type"); q = v[v.side == 1]; print(q.groupby("exit_reason")[["fill", "cost"]].agg(["mean", "size"]).round(3).to_string())
print("copies counts (rows per lot)", x.groupby("arena").copies.value_counts().unstack().to_string()); print("lots per symbol-side-day", x.groupby("arena").apply(lambda q: len(q) / q.groupby(["date", "symbol", "side"]).ngroups).to_dict())
