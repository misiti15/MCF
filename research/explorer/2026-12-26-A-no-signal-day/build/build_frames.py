"""Setup-independent 5-minute lab frame per session, rebuilt from the recorded 1-minute packs exactly as LabStrategy.generate does
(prior 60 five-minute bars as warm-up, prior-day levels and ATR from the 1day pack). One parquet per session, plus the priors table
(adv, atr, prev_*, opening relative volume). No prices after the session are used. Educational only - not financial advice.
usage: build_frames.py SCRATCH DAY..."""
import os, sys, time, datetime as dt
from pathlib import Path
os.environ["MCF_REPLAY_PACKS"] = "0"; sys.path.insert(0, "/home/user/MCF"); S = Path(sys.argv[1])
import numpy as np, pandas as pd
from mcf.replay import store
from mcf import features as F
from mcf.data.bars import resample
from mcf.research.heat import heat_frame
from mcf.research.setup_lab import extra_features
NY = "America/New_York"; NEED = {"SPY", "QQQ", "IWM", "DIA"}; PIN = set((S / "pins.txt").read_text().split())
def pack(d):
    p = S / f"packs_all/full-{d}.parquet"; return p if p.exists() else S / f"packs_all/1min-{d}.parquet"
def rd(d, k="1min"):
    x = store.read_pack(pack(d) if k == "1min" else S / f"packs_all/1day-{d}.parquet"); x["ts"] = x.ts.dt.tz_convert(NY); return x
def five(x):
    x = x.assign(ts=x.ts.dt.floor("5min")); return x.groupby(["symbol", "ts"], sort=True).agg(open=("open", "first"), high=("high", "max"), low=("low", "min"), close=("close", "last"), volume=("volume", "sum")).reset_index()
def day(d):
    t0 = time.time(); D = pd.Timestamp(d).date(); uni = set(pd.read_csv(S / f"uni/primary_{d}.csv.gz", keep_default_na=False, usecols=["symbol"]).symbol) | NEED | PIN
    x = rd(d); t = x.ts.dt.time; x = x[(t >= dt.time(9, 30)) & (t < dt.time(16, 0))]
    dy = rd(d, "1day"); dy["day"] = dy.ts.dt.date; dy = dy[dy.day < D]; ref = dy.set_index(["symbol", "day"]).close
    alld = sorted(f.name[5:15] for f in (S / "packs_all").glob("1min-*.parquet")); prev = [y for y in alld if y < d and (D - pd.Timestamp(y).date()).days <= 24]
    # warm-up: last 60 five-minute bars, looking back over 4 sessions; opening 5-minute volume over the last 14
    P5, V5 = [], []
    for y in prev[::-1]:
        if len(P5) < 4:
            q = rd(y); tt = q.ts.dt.time; q = q[(tt >= dt.time(9, 30)) & (tt < dt.time(16, 0)) & q.symbol.isin(uni)]; b = five(q)
            last = b.groupby("symbol").close.last(); r = ref[ref.index.get_level_values(1) == pd.Timestamp(y).date()].droplevel(1); k = (r / last).dropna(); k = k[(k - 1).abs() > .15]   # split since that session
            if len(k):
                g = b.symbol.map(k).fillna(1.0).to_numpy()
                for c in ("open", "high", "low", "close"): b[c] = b[c] * g
                b["volume"] = b["volume"] / g
            P5.append(b); v = b[b.ts.dt.time == dt.time(9, 30)]
        else:
            q = rd(y); m = q.ts.dt.hour * 60 + q.ts.dt.minute; v = q[(m >= 570) & (m < 575)].groupby("symbol", as_index=False).volume.sum()
        V5.append(v.set_index("symbol").volume.rename(y))
    allp = pd.concat(V5[:14], axis=1); op = allp.fillna(0).where(allp.count(axis=1) >= 5).mean(axis=1)   # a session without an opening bar counts 0, as in cum_volume_profile
    prior5 = {s: g.drop(columns="symbol").set_index("ts").tail(60) for s, g in pd.concat(P5[::-1]).groupby("symbol")}
    a = {}
    for s, g in dy[dy.symbol.isin(uni)].groupby("symbol"):
        g = g.sort_values("ts").tail(30)
        if len(g) < 15: continue
        l = g.iloc[-1]; a[s] = dict(prev_close=l.close, prev_high=l.high, prev_low=l.low, atr=float(F.atr(g.set_index("ts")[["open", "high", "low", "close", "volume"]]).iloc[-1]), adv=float((g.close * g.volume).tail(20).mean()), prev_ret=l.close / g.close.iloc[-2] - 1, last_day=str(l.day))
    pr = pd.DataFrame(a).T; m = x.ts.dt.hour * 60 + x.ts.dt.minute; ov = x[(m >= 570) & (m < 575)].groupby("symbol").volume.sum()
    for c in pr.columns:
        if c != "last_day": pr[c] = pr[c].astype(float)
    pr["orv"] = ov.reindex(pr.index) / op.reindex(pr.index); pr["warm"] = [len(prior5.get(s, ())) for s in pr.index]; pr["prev_in"] = [s in prior5 and str(prior5[s].index[-1].date()) == prev[-1] for s in pr.index]
    pr.rename_axis("symbol").to_parquet(S / f"pri/{d}.parquet")
    ok = pr[((pr.prev_close >= 5) & (pr.atr / pr.prev_close >= .01) & ((pr.adv >= 5e6) | ((pr.adv >= 1e6) & (pr.orv >= 3)))) | pr.index.isin(NEED | PIN)].index; out = []
    for s, b in x[x.symbol.isin(ok)].groupby("symbol"):
        b = b.drop(columns="symbol").set_index("ts"); p = pr.loc[s]; d5 = resample(b, "5min"); le = b.index[-1] + pd.Timedelta(minutes=1); d5 = d5[d5.index + pd.Timedelta(minutes=5) <= le]
        if d5.empty or not p.atr > 0: continue
        h5 = prior5.get(s); hist = d5 if h5 is None or h5.empty else pd.concat([h5, d5])
        f = heat_frame(hist); f["atr_d"] = p.atr; f = f.join(extra_features(hist, f)).iloc[-len(d5):].copy()
        f["volume"] = d5.volume.to_numpy(float); f["gap"] = (float(d5.open.iloc[0]) / p.prev_close - 1) * 100
        f["dist_pdh_atr"] = (p.prev_high - f.close) / p.atr; f["dist_pdl_atr"] = (f.close - p.prev_low) / p.atr; f["symbol"] = s; out.append(f)
    f = pd.concat(out); f.index.name = "ts"; f = f[f.tod <= 1505]
    f.reset_index().to_parquet(S / f"frames/{d}.parquet", compression="zstd", index=False); print(d, "symbols", f.symbol.nunique(), "rows", len(f), "cols", f.shape[1], "warm<60", int((pr.loc[ok].warm < 60).sum()), "no prev session", int((~pr.loc[ok].prev_in).sum()), round(time.time() - t0), "s", flush=True)
if __name__ == "__main__":
    for d in sys.argv[2:]: day(d)
