"""GW10 step 3: rebuilt excursions / geometry per lot (PREREG 'Data'). python -I <this> <workdir>.
Educational only - not financial advice."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
W = Path(sys.argv[1]); NY = "America/New_York"
T = pd.read_parquet(W / "lots.parquet")
dl = pd.read_parquet(W / "daily.parquet"); dl["d"] = dl.ts.dt.strftime("%Y-%m-%d"); dl = dl.sort_values(["symbol", "d"])
dl["pc"] = dl.groupby("symbol").close.shift()
dl["tr"] = np.maximum(dl.high, dl.pc) - np.minimum(dl.low, dl.pc)
atr = {}
for s, g in dl.groupby("symbol"):
    g = g.set_index("d")
    atr[s] = g.tr.rolling(14).mean().shift()  # as of the prior session
rows = []
for day, g in T.groupby("date"):
    b = pd.read_parquet(W / "bars" / f"{day}.parquet"); b["ts"] = b.ts.dt.tz_convert(NY)
    end = pd.Timestamp(f"{day} 12:55" if day == "2026-12-24" else f"{day} 15:55", tz=NY)
    bs = {s: x.set_index("ts").sort_index() for s, x in b.groupby("symbol")}
    for r in g.itertuples():
        o = {"id": r.id, "acct": r.acct}
        s, e, risk, tg = int(r.side), float(r.entry), abs(float(r.entry) - float(r.stop)), r.target
        a = atr.get(r.symbol)
        o["atr"] = float(a.get(day, np.nan)) if a is not None else np.nan
        x = bs.get(r.symbol)
        if x is None or not risk:
            rows.append(o); continue
        t0 = r.et.floor("1min") + pd.Timedelta(minutes=1); t1 = r.xt.floor("1min")
        xr = s * (float(r.exit) - e) / risk
        held = x[(x.index >= t0) & (x.index <= t1)]
        fav = (s * ((held.high if s == 1 else held.low) - e) / risk) if len(held) else pd.Series(dtype=float)
        adv = (s * ((held.low if s == 1 else held.high) - e) / risk) if len(held) else pd.Series(dtype=float)
        o["mfe_h"] = max(fav.max() if len(fav) else -np.inf, xr); o["mae_h"] = min(adv.min() if len(adv) else np.inf, xr)
        o["t_mfe"] = ((fav.idxmax() - r.et).total_seconds() / 60) if len(fav) and fav.max() >= xr else (r.xt - r.et).total_seconds() / 60
        o["nbars_h"] = len(held)
        day_ = x[(x.index >= t0) & (x.index <= end)]
        if len(day_):
            fd = s * ((day_.high if s == 1 else day_.low) - e) / risk
            ad = s * ((day_.low if s == 1 else day_.high) - e) / risk
            o["mfe_day"] = fd.max(); o["mae_day"] = ad.min()
            o["mfe_day_atr"] = fd.max() * risk / o["atr"] if o["atr"] == o["atr"] and o["atr"] > 0 else np.nan
            if tg is not None and tg == tg:
                tol = max(0.02, 0.0003 * float(tg))
                hit = (day_.high >= tg + tol) if s == 1 else (day_.low <= tg - tol)
                stp = (day_.low <= r.stop) if s == 1 else (day_.high >= r.stop)
                o["reach_tgt_day"] = bool(hit.any())
                th = hit.idxmax() if hit.any() else None; ts_ = stp.idxmax() if stp.any() else None
                o["tgt_before_stop"] = bool(th is not None and (ts_ is None or th < ts_))
                pre = held[held.index < t1]
                ph = (pre.high >= tg + tol) if s == 1 else (pre.low <= tg - tol)
                o["missed_tgt"] = bool(ph.any()) and r.exit_reason != "target"
        rows.append(o)
E = pd.DataFrame(rows)
T = T.merge(E, on=["id", "acct"], how="left")
T["risk"] = (T.entry - T.stop).abs()
T["tgt_r"] = T.side * (T.target - T.entry) / T.risk
T["tgt_atr"] = (T.target - T.entry).abs() / T.atr
T["stop_atr"] = T.risk / T.atr
T["hold_min"] = (T.xt - T.et).dt.total_seconds() / 60
q = np.where(T.side == 1, T.q_ask, T.q_bid).astype(float)
T["eslip_r"] = T.side * (T.entry - q) / T.risk
T["eslip_bps"] = T.side * (T.entry - q) / q * 1e4
T.to_parquet(W / "lots_x.parquet")
print(len(T), T.mfe_h.notna().mean().round(4), T.reach_tgt_day.notna().mean().round(4), T.atr.notna().mean().round(4))
