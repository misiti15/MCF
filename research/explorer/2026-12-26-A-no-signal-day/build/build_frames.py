"""Setup-independent 5-minute lab frame per session, rebuilt from the recorded 1-minute packs exactly as LabStrategy.generate does
(prior 60 five-minute bars as warm-up, prior-day levels and ATR from the 1day pack). One parquet per session, plus the priors table
(adv, atr, prev_*, opening relative volume). No prices after the session are used. Educational only - not financial advice.
usage: build_frames.py SCRATCH DAY...          (first build)
       build_frames.py SCRATCH five              (cache of 5-minute bars per recorded session, all universe names)
       build_frames.py SCRATCH fill DAY...       (T1: missing daily priors, unknown opening ratio; see fill())
       build_frames.py SCRATCH patch DAY...      (T1 fix of the critic's bugs A and B, see patch(); frames/ and pri/ are replaced, first build kept in frames_v1/ and pri_v1/)"""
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
def five_cache():
    """5-minute bars of every recorded session for every name in any of the window's universe files."""
    (S / "five").mkdir(exist_ok=True); uni = set(NEED | PIN)
    for f in (S / "uni").glob("primary_*.csv.gz"): uni |= set(pd.read_csv(f, keep_default_na=False, usecols=["symbol"]).symbol)
    for f in sorted((S / "packs_all").glob("1min-*.parquet")):
        y = f.name[5:15]; o = S / f"five/{y}.parquet"
        if o.exists(): continue
        q = rd(y); m = q.ts.dt.hour * 60 + q.ts.dt.minute; b = five(q[(m >= 570) & (m < 960) & q.symbol.isin(uni)]); b.to_parquet(str(o) + ".tmp", index=False); os.replace(str(o) + ".tmp", o); print("five", y, len(b), flush=True)
def patch(d):
    """Bug A: names with fewer than 60 warm-up bars get up to 24 days of earlier sessions (Prior.tail5 as priors.build_priors makes it).
    Bug B: opening volume ratio of the $1-5M tier = DayContext.rvol at the name's fifth bar against priors._profile. Only those names' rows change."""
    from mcf.data.priors import _profile
    t0 = time.time(); D = pd.Timestamp(d).date(); pr = pd.read_parquet(S / f"pri/{d}.parquet")
    if "orv_v1" in pr: print(d, "already patched"); return
    base = (pr.prev_close >= 5) & (pr.atr / pr.prev_close >= .01); tier = pr.index[base & (pr.adv >= 1e6) & (pr.adv < 5e6)]
    dy = rd(d, "1day"); dy["day"] = dy.ts.dt.date; dy = dy[dy.day < D]; ref = dy.set_index(["symbol", "day"]).close
    alld = sorted(f.name[5:15] for f in (S / "packs_all").glob("1min-*.parquet")); prev = [y for y in alld if y < d and (D - pd.Timestamp(y).date()).days <= 24]
    want = set(tier) | set(pr.index[(pr.warm < 60) & base & (pr.adv >= 1e6)]) | ((NEED | PIN) & set(pr.index[pr.warm < 60])); P = []
    for y in prev:
        b = pd.read_parquet(S / f"five/{y}.parquet"); b = b[b.symbol.isin(want)]; last = b.groupby("symbol").close.last()
        r = ref[ref.index.get_level_values(1) == pd.Timestamp(y).date()].droplevel(1); k = (r / last).dropna(); k = k[(k - 1).abs() > .15]
        if len(k):
            g = b.symbol.map(k).fillna(1.0).to_numpy(); b = b.assign(**{c: b[c] * g for c in ("open", "high", "low", "close")}, volume=b.volume / g)
        P.append(b)
    h = {s: g.drop(columns="symbol").set_index("ts") for s, g in pd.concat(P).groupby("symbol")}
    for s in h: h[s].index = h[s].index.tz_convert(NY)
    x = rd(d); t = x.ts.dt.time; x = x[(t >= dt.time(9, 30)) & (t < dt.time(16, 0)) & x.symbol.isin(want)]; today = {s: g.drop(columns="symbol").set_index("ts") for s, g in x.groupby("symbol")}
    orv = {}
    for s in tier:
        b = today.get(s); a = _profile(h[s], 5) if s in h else None
        if b is None or a is None: orv[s] = np.nan; continue
        i = min(4, len(b) - 1); q = a[min(max(b.index[i].hour * 60 + b.index[i].minute - 570, 0), len(a) - 1)]; orv[s] = b.volume.iloc[:i + 1].sum() / q if q > 0 else np.nan
    pr["orv_v1"] = pr.orv; pr["warm_v1"] = pr.warm; pr.loc[tier, "orv"] = pd.Series(orv, dtype=float).reindex(tier)
    f = pd.read_parquet(S / f"frames/{d}.parquet"); have = set(f.symbol); ok = set(pr.index[base & ((pr.adv >= 5e6) | ((pr.adv >= 1e6) & (pr.orv >= 3)))]) | ((NEED | PIN) & set(pr.index))
    new = ok - have; drop = have - ok; redo = (ok & set(pr.index[pr.warm < 60])) | new; out = []
    for s in sorted(redo):
        b = today.get(s); p = pr.loc[s]
        if b is None: continue
        d5 = resample(b, "5min"); d5 = d5[d5.index + pd.Timedelta(minutes=5) <= b.index[-1] + pd.Timedelta(minutes=1)]
        if d5.empty or not p.atr > 0: continue
        h5 = h[s].tail(60) if s in h else None; pr.loc[s, "warm"] = 0 if h5 is None else len(h5); hist = d5 if h5 is None else pd.concat([h5, d5])
        g = heat_frame(hist); g["atr_d"] = p.atr; g = g.join(extra_features(hist, g)).iloc[-len(d5):].copy()
        g["volume"] = d5.volume.to_numpy(float); g["gap"] = (float(d5.open.iloc[0]) / p.prev_close - 1) * 100
        g["dist_pdh_atr"] = (p.prev_high - g.close) / p.atr; g["dist_pdl_atr"] = (g.close - p.prev_low) / p.atr; g["symbol"] = s; out.append(g)
    if out:
        o = pd.concat(out); o.index.name = "ts"; o = o[o.tod <= 1505].reset_index(); o["ts"] = o.ts.astype(f.ts.dtype); o = o.astype({c: f[c].dtype for c in ("tod", "vwapReclaim", "bear_div", "bull_div")})
        f = pd.concat([f[~f.symbol.isin(redo | drop)], o[f.columns]]).sort_values(["symbol", "ts"], kind="stable")
    for k in ("frames", "pri"): (S / f"{k}_v1").mkdir(exist_ok=True)
    f.to_parquet(S / f"frames/{d}.new", compression="zstd", index=False); pr.to_parquet(S / f"pri/{d}.new")
    for k in ("frames", "pri"): os.replace(S / f"{k}/{d}.parquet", S / f"{k}_v1/{d}.parquet"); os.replace(S / f"{k}/{d}.new", S / f"{k}/{d}.parquet")
    print(d, "patched: tier names", len(tier), "newly admitted", len(new & set(f.symbol)), "dropped", len(drop), "warm-up rebuilt", len(set(redo) - new), "names", f.symbol.nunique(), "rows", len(f), round(time.time() - t0), "s", flush=True)
def fill(d):
    """T1 additions after calibration (run once, after patch). C: names in an account's universe but missing from that day's daily pack (41 on 12-02, 62 on 12-15, 0-3 else):
    priors from the next recorded daily pack, sessions before the day only. D: $1-5M names whose opening ratio can't be rebuilt (under 5 recorded sessions): their rows go to
    frames_unknown/, never into frames/."""
    from mcf.data.priors import _profile
    D = pd.Timestamp(d).date(); pr = pd.read_parquet(S / f"pri/{d}.parquet")
    if "filled" in pr: print(d, "already filled"); return
    uni = set()
    for f in (S / "uni").glob(f"*_{d}.csv.gz"): uni |= set(pd.read_csv(f, keep_default_na=False, usecols=["symbol"]).symbol)
    mis = uni - set(pr.index); add = {}; later = sorted(f.name[5:15] for f in (S / "packs_all").glob("1day-*.parquet") if f.name[5:15] >= d)[:2]; dy = pd.concat([rd(y, "1day").assign(src=y) for y in later]) if mis else None
    for s in sorted(mis):
        for y in later:
            g = dy[(dy.src == y) & (dy.symbol == s) & (dy.ts.dt.date < D)].sort_values("ts").tail(30)
            if len(g) >= 15: break
        if len(g) < 15: continue
        l = g.iloc[-1]; add[s] = dict(prev_close=l.close, prev_high=l.high, prev_low=l.low, atr=float(F.atr(g.set_index("ts")[["open", "high", "low", "close", "volume"]]).iloc[-1]), adv=float((g.close * g.volume).tail(20).mean()), prev_ret=l.close / g.close.iloc[-2] - 1, last_day=str(l.ts.date()))
    pr["filled"] = False
    if add: A = pd.DataFrame(add).T; A = A.astype({c: float for c in A.columns if c != "last_day"}); A["filled"] = True; pr = pd.concat([pr, A.reindex(columns=pr.columns)]); pr["filled"] = pr.filled.astype(bool)
    base = (pr.prev_close >= 5) & (pr.atr / pr.prev_close >= .01) & (pr.adv >= 1e6); tier = base & (pr.adv < 5e6); unk = set(pr.index[tier & pr.orv.isna() & ~pr.filled]); want = unk | set(add); H, V = [], {}
    alld = sorted(f.name[5:15] for f in (S / "packs_all").glob("1min-*.parquet")); prev = [y for y in alld if y < d and (D - pd.Timestamp(y).date()).days <= 24]
    for y in prev: b = pd.read_parquet(S / f"five/{y}.parquet"); H.append(b[b.symbol.isin(want)])
    h = {s: g.drop(columns="symbol").set_index("ts") for s, g in pd.concat(H).groupby("symbol")}
    for s in h: h[s].index = h[s].index.tz_convert(NY)
    x = rd(d); t = x.ts.dt.time; x = x[(t >= dt.time(9, 30)) & (t < dt.time(16, 0)) & x.symbol.isin(want)]; today = {s: g.drop(columns="symbol").set_index("ts") for s, g in x.groupby("symbol")}
    f = pd.read_parquet(S / f"frames/{d}.parquet"); out, un = [], []
    for s in sorted(want):
        b = today.get(s); p = pr.loc[s]; a = _profile(h[s], 5) if s in h else None
        if b is None or not p.atr > 0: continue
        if s in add:
            i = min(4, len(b) - 1); q = a[min(max(b.index[i].hour * 60 + b.index[i].minute - 570, 0), len(a) - 1)] if a is not None else 0; pr.loc[s, "orv"] = b.volume.iloc[:i + 1].sum() / q if q > 0 else np.nan; pr.loc[s, "warm"] = min(60, len(h[s])) if s in h else 0
        d5 = resample(b, "5min"); d5 = d5[d5.index + pd.Timedelta(minutes=5) <= b.index[-1] + pd.Timedelta(minutes=1)]
        if d5.empty: continue
        h5 = h[s].tail(60) if s in h else None; hist = d5 if h5 is None else pd.concat([h5, d5]); g = heat_frame(hist); g["atr_d"] = p.atr; g = g.join(extra_features(hist, g)).iloc[-len(d5):].copy()
        g["volume"] = d5.volume.to_numpy(float); g["gap"] = (float(d5.open.iloc[0]) / p.prev_close - 1) * 100; g["dist_pdh_atr"] = (p.prev_high - g.close) / p.atr; g["dist_pdl_atr"] = (g.close - p.prev_low) / p.atr; g["symbol"] = s
        o = pr.loc[s, "orv"]
        if s in add and base[s] and (p.adv >= 5e6 or o >= 3): out.append(g)
        elif base[s] and np.isnan(o): un.append(g)
    def tidy(L): o = pd.concat(L); o.index.name = "ts"; o = o[o.tod <= 1505].reset_index(); o["ts"] = o.ts.astype(f.ts.dtype); return o.astype({c: f[c].dtype for c in ("tod", "vwapReclaim", "bear_div", "bull_div")})[f.columns]
    (S / "frames_unknown").mkdir(exist_ok=True); (tidy(un) if un else f.iloc[:0]).to_parquet(S / f"frames_unknown/{d}.parquet", index=False)
    if out: f = pd.concat([f, tidy(out)]).sort_values(["symbol", "ts"], kind="stable"); f.to_parquet(S / f"frames/{d}.new", compression="zstd", index=False); os.replace(S / f"frames/{d}.new", S / f"frames/{d}.parquet")
    pr.rename_axis("symbol").to_parquet(S / f"pri/{d}.new"); os.replace(S / f"pri/{d}.new", S / f"pri/{d}.parquet"); print(d, "universe names without priors", len(mis), "priors filled", len(add), "frames added", len(out), "opening ratio unknown", len(un), flush=True)
if __name__ == "__main__":
    if sys.argv[2] == "fill":
        for d in sys.argv[3:]: fill(d)
    elif sys.argv[2] == "five": five_cache()
    elif sys.argv[2] == "patch":
        for d in sys.argv[3:]: patch(d)
    else:
        for d in sys.argv[2:]: day(d)
