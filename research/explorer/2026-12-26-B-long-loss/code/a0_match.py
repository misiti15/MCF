"""B15 plan critic: independent rebuild of the 20 similar stocks for a few days (plain loops) and who they are. No outcome average.
Educational only - not financial advice."""
import os
from pathlib import Path
import numpy as np, pandas as pd
import lib15
S = Path(os.environ["B15"]); NY = "America/New_York"; x = lib15.load(); out = []
for d in ["2026-10-14", "2026-11-12", "2026-11-25", "2026-12-08", "2026-12-17"]:
    h = pd.read_parquet(S / f"bars/1day-{d}.parquet"); h["d"] = h.ts.dt.tz_convert(NY).dt.date.astype(str); h = h[h.d < d]; f = {k: h.pivot(index="d", columns="symbol", values=k).iloc[-40:] for k in ("open", "high", "low", "close", "volume")}
    pc = f["close"].shift(); tr = np.maximum(f["high"], pc) - np.minimum(f["low"], pc); rt = f["close"] / pc - 1; b = pd.read_parquet(S / f"bars/1min-{d}.parquet", columns=["symbol", "ts", "close"]); t = b.ts.dt.tz_convert(NY); b["m"] = t.dt.hour * 60 + t.dt.minute - 570; b = b[(b.m >= 0) & (b.m < 390)]
    C = b.pivot(index="m", columns="symbol", values="close"); cnt = C.notna().sum(); C = C.reindex(range(390)).ffill(); n = f["close"].notna().sum(); px = f["close"].ffill().iloc[-1]
    u = pd.DataFrame(dict(n=n, px=px, atr=tr.iloc[-20:].mean() / px, adv=(f["close"] * f["volume"]).iloc[-20:].mean())); m = rt.SPY; k = rt.notna().mul(m.notna(), axis=0); A = pd.DataFrame(np.where(k, m.to_numpy()[:, None], np.nan), index=rt.index, columns=rt.columns); u["beta"] = ((rt.where(k) - rt.where(k).mean()) * (A - A.mean())).sum() / ((A - A.mean()) ** 2).sum()
    u = u[(u.n >= 30) & u.beta.notna() & (u.atr > 0)]; pl = u[(u.adv >= 20e6) & (u.px >= 5)]; pl = pl[[s in cnt.index and cnt[s] >= 60 and s != "SPY" for s in pl.index]]; f3 = lambda q: np.c_[np.log(q.atr), np.log(q.adv), np.clip(q.beta, -4, 6)]; mu, sd = f3(pl).mean(0), f3(pl).std(0, ddof=1); ZP = (f3(pl) - mu) / sd
    prev = f["close"].iloc[-1]; first = C.iloc[:30].bfill().iloc[0]; gap = (first / prev.reindex(first.index) - 1).abs(); y = x[(x.date == d) & (x.copies == 1) & (x.es >= 60) & x.symbol.isin(u.index)]
    for r in y.sample(min(30, len(y)), random_state=15).itertuples():
        me, mx = int(r.es // 60), int(x.at[r.Index, "xs"] // 60); q = ((f3(u.loc[[r.symbol]]) - mu) / sd - ZP); s = pd.Series((q ** 2).sum(1), index=pl.index).drop(r.symbol, errors="ignore"); rr = C.iloc[mx - 1] / C.iloc[me - 1] - 1; s = s[rr.reindex(s.index).notna()]; top = s.nsmallest(20).index; co = rt[top].corrwith(rt[r.symbol])
        out.append((d, r.symbol, r.side, abs(rr[top].mean() - r.ret_sim) * 1e4, abs(u.beta[r.symbol] - r.beta), len(pl) - r.pool, (co.abs() > .95).sum(), (rt[top].corrwith(rt.SPY).abs() > .9).sum(), gap.get(r.symbol, np.nan)))
o = pd.DataFrame(out, columns="date symbol side sim_diff_bp beta_diff pool_diff twins_in20 index_like_in20 open_gap".split()); o.to_csv(lib15.RES / "a0_match.csv", index=False); print(o.groupby("date")[["sim_diff_bp", "beta_diff", "pool_diff", "twins_in20", "index_like_in20", "open_gap"]].agg(["mean", "max"]).round(4).to_string()); print("lots with any twin (|corr|>0.95) among the 20:", (o.twins_in20 > 0).mean(), "| >=5:", (o.twins_in20 >= 5).mean()); print(o[o.twins_in20 > 2].symbol.value_counts().head(20).to_dict())
