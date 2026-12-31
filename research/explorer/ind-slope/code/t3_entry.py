"""I9 / T3 Live, step 2 (BLIND): the slope / trend readings AT ENTRY, on the rules' own scale, for every closed Live trade (run kind "paper"; Graveyard included as its own account).
This script never reads R, P/L, exit or price columns of the journals: the SQL below selects ids, setup, side, date, symbol and signal time only.

usage: t3_entry.py JOURNALS LIVE SCRATCH        env END=YYYY-MM-DD (last COMPLETE session, default 2026-12-30; later trades dropped and counted), ONLY=YYYY-MM-DD[,..], WORKERS (default 2), MCF_ROOT
       t3_entry.py --cutcheck LIVE              real bars, inputs only: the reading at 6 clock times must not change when later bars are deleted
       t3_entry.py --selftest                   made-up bars only: hand re-computation of the six readings, bar-choice rules, no look-ahead
  JOURNALS  *.db (the 9 testing accounts) and graveyard/*.db (t3_refresh_journals.sh)
  LIVE      fetch_live.py output: m1/<date>.parquet (1-min raw bars), p5/<date>.parquet (prior sessions' 5-min raw bars), daily_raw.parquet, daily_split.parquet
writes SCRATCH/t3_entry.parquet (one row per trade: account, id, setup, side, date, symbol, sig, the 6 readings UNSIGNED, bar and flags) and SCRATCH/t3_entry_coverage.csv

The reading = the value on the LAST 5-MIN BAR THAT HAD ENDED BY THE SIGNAL TIME, computed by the code the rules run (PREREG T3: "5-min bars, the code's definitions"):
  frame     exactly the live LabStrategy frame (mcf/strategies/setups.py generate): mcf.data.bars.resample(1-min, "5min"); hist = the last 60 prior 5-min bars (the runner's `tail5`,
            PRIOR5_BARS) + today's bars; mcf.research.heat.heat_frame(hist); atr_d set; mcf.research.setup_lab.extra_features; today's rows kept.
  indicators mcf.research.arena.indicators.compute(frame, context=False): defined on the 09:50..15:00 bar closes only, in-day (so slope6_atr exists from the 10:15 bar, emaDiff_chg3
            from the 10:05 bar; a signal outside 09:50..15:00 has no compute() reading: counted).
  slope6_atr       least-squares slope of the last 6 closes per bar / daily ATR (compute)             x1 = side x this   (primary)
  emaDiff          (EMA9 - EMA21) / EMA21 x 100 of 5-min closes, carried over the 60 prior bars (frame) x2 = side x this   (primary)
  emaDiff_chg3     emaDiff - emaDiff 3 bars earlier (compute)                                          described
  sma20_slope_pct  (SMA20 / SMA20 5 bars earlier - 1) x 100 (frame)                                    described
  fromOpen_atr     (close - today's open) / daily ATR (compute)                                        described
  a950_datr        (close of that 5-min bar - P950) / daily ATR, P950 = close of the last 1-min bar that ended by 09:50:00; only for bars ending after 09:50 (earlier: missing, counted)
  daily ATR = mean of the prior 14 daily true ranges from split-adjusted daily SIP bars (all 14 needed; I1's t3_live_daily.py). A symbol-day whose close on that day or on the prior
  session differs between raw and split-adjusted daily bars (> 0.2%) is dropped and counted (the 1-min bars are raw). This is the PREREG's ATR, not the runner's own (mcf/features.atr).
No look-ahead: a 5-min bar is used only if bar start + 5 min <= signal time; every column is causal (--selftest and the cut-off check below re-build the frame from the bars that had
ended by the signal and compare). Educational only - not financial advice."""
import glob, os, sqlite3, sys, warnings
from pathlib import Path
import numpy as np, pandas as pd
ROOT = os.environ.get("MCF_ROOT", "/home/user/MCF"); sys.path.insert(0, ROOT); warnings.simplefilter("ignore")
NY = "America/New_York"; A = "2026-10-06"; PRIOR5 = 60
READ = ["slope6_atr", "emaDiff", "emaDiff_chg3", "sma20_slope_pct", "fromOpen_atr", "a950_datr"]; PRIM = READ[:2]
NAME = {"mcf-data": "Testing H", "mcf-data-testing": "Testing G", "mcf-data-testing2": "Testing A", "mcf-data-explore1": "Testing B", "mcf-data-livelab": "Testing C", "mcf-data-testingd": "Testing D", "mcf-data-testinge": "Testing E",
        "mcf-data-testingf": "Testing F", "mcf-data-gen": "Setup Generator", "mcf-data-graveyard": "Graveyard"}
SQL = "select t.id, t.symbol, t.strategy as setup, t.side, t.date, t.signal_time from trades t join runs r on r.id = t.run_id where r.kind = 'paper' and t.exit_time is not null"    # no R, no P/L, no prices
COLS = {"o": "open", "h": "high", "l": "low", "c": "close", "v": "volume"}


def frame(m1, p5, atr_d):
    """one symbol-day. m1 = today's 1-min bars, p5 = prior 5-min bars (both: tz-aware New York index = bar start, columns open high low close volume; RTH only), atr_d = daily ATR.
    -> DataFrame per 5-min bar of today: end (bar end, tz-aware), tod, the 6 readings, n_prior"""
    from mcf.data.bars import resample
    from mcf.research.heat import heat_frame
    from mcf.research.setup_lab import extra_features
    from mcf.research.arena.indicators import compute
    d5 = resample(m1, "5min")
    if d5.empty: return None
    pr = p5.tail(PRIOR5) if p5 is not None and len(p5) else None; hist = d5 if pr is None else pd.concat([pr, d5])
    f = heat_frame(hist); f["atr_d"] = atr_d; f = f.join(extra_features(hist, f)).iloc[-len(d5):].copy()
    x = compute(f, names=["slope6_atr", "emaDiff_chg3", "fromOpen_atr", "ret_since950_atr"], context=False)
    o = pd.DataFrame({"end": d5.index + pd.Timedelta(minutes=5), "tod": f.tod.to_numpy(), "slope6_atr": x.slope6_atr.to_numpy(float), "emaDiff": f.emaDiff.to_numpy(float), "emaDiff_chg3": x.emaDiff_chg3.to_numpy(float),
                      "sma20_slope_pct": f.sma20_slope_pct.to_numpy(float), "fromOpen_atr": x.fromOpen_atr.to_numpy(float), "code_since950": x.ret_since950_atr.to_numpy(float), "c5": d5.close.to_numpy(float)})
    mi = (m1.index.hour * 60 + m1.index.minute).to_numpy(); a = m1.close.to_numpy(float)[mi < 590]; p950 = a[-1] if len(a) else np.nan        # last 1-min bar that ended by 09:50:00
    o["a950_datr"] = np.where(o.tod.to_numpy() > 950, (o.c5 - p950) / atr_d if atr_d and atr_d > 0 else np.nan, np.nan); o["n_prior"] = 0 if pr is None else len(pr); return o
def at(F, sig):
    """rows of frame() at the signal times (tz-aware): the last 5-min bar with end <= signal; -1 = none"""
    e = F.end.dt.tz_convert("UTC").dt.tz_localize(None).to_numpy(dtype="datetime64[ns]"); q = pd.DatetimeIndex(sig).tz_convert("UTC").tz_localize(None).to_numpy(dtype="datetime64[ns]")
    i = np.searchsorted(e, q, side="right") - 1; return i, np.where(i >= 0, (q - e[np.maximum(i, 0)]) / np.timedelta64(1, "s"), np.nan)
def bars(x):
    """fetch_live layout (symbol, t, o, h, l, c, v) of ONE symbol -> the bars frame mcf code expects, RTH 09:30..15:59, time order"""
    x = x.sort_values("t"); b = x.rename(columns=COLS).set_index("t")[list(COLS.values())].astype(float); m = b.index.hour * 60 + b.index.minute; return b[(m >= 570) & (m < 960)]
def daily(L):
    """-> symbol, date, datr (mean of the prior 14 daily true ranges, split-adjusted), split (raw != split-adjusted close on the day or the prior session)"""
    d = pd.read_parquet(L / "daily_split.parquet").sort_values(["symbol", "date"]).reset_index(drop=True); r = pd.read_parquet(L / "daily_raw.parquet")[["symbol", "date", "c"]].rename(columns={"c": "c_raw"})
    d = d.merge(r, on=["symbol", "date"], how="left"); g = d.groupby("symbol"); pc = g.c.shift(); d["tr"] = np.fmax(d.h - d.l, np.fmax((d.h - pc).abs(), (d.l - pc).abs())); d.loc[pc.isna(), "tr"] = np.nan
    d["datr"] = d.groupby("symbol").tr.transform(lambda s: s.rolling(14, min_periods=14).mean().shift(1)); bad = ~((d.c / d.c_raw - 1).abs() <= .002); d["split"] = bad | bad.groupby(d.symbol).shift(1, fill_value=True); return d[["symbol", "date", "datr", "split"]]
def trades(J, end, only=None):
    P = []
    for f in sorted(glob.glob(str(J / "*.db")) + glob.glob(str(J / "graveyard" / "*.db"))):
        c = sqlite3.connect(f"file:{f}?mode=ro", uri=True); q = pd.read_sql(SQL, c); c.close(); q.insert(0, "account", NAME[Path(f).stem]); P.append(q)
    t = pd.concat(P, ignore_index=True); t["date"] = t.date.str[:10]; n = len(t); late = int((t.date > end).sum()); t = t[t.date.between(A, end)]
    if only: t = t[t.date.isin(only)]
    t["sig"] = pd.to_datetime(t.signal_time, utc=True, format="mixed"); print(f"closed Live trades {n} | after END={end}: {late} dropped | kept {len(t)} ({(t.account == 'Graveyard').sum()} Graveyard), sessions {t.date.nunique()}, no signal time {int(t.sig.isna().sum())}")
    return t.drop(columns="signal_time").reset_index(drop=True)
def one_day(a):
    """readings of one session's trades -> DataFrame indexed like the trades"""
    d, g, L, D = a; f1, f5 = L / "m1" / f"{d}.parquet", L / "p5" / f"{d}.parquet"
    if not f1.exists(): return d, None
    b1 = dict(tuple(pd.read_parquet(f1).groupby("symbol"))); b5 = dict(tuple(pd.read_parquet(f5).groupby("symbol"))) if f5.exists() else {}; out = []
    for s, u in g.groupby("symbol"):
        k = D.get((s, d)); atr = k[0] if k is not None else np.nan; split = bool(k[1]) if k is not None else False; x = pd.DataFrame(index=u.index, columns=READ + ["tod", "stale_s", "n_prior"], dtype=float)
        x["no_bars"] = s not in b1; x["no_daily"] = (s in b1) and (k is None or not np.isfinite(atr)); x["split"] = split
        if s in b1 and not split:
            p5 = bars(b5[s]) if s in b5 else None; p5 = p5[p5.index.strftime("%Y-%m-%d") < d] if p5 is not None else None
            F = frame(bars(b1[s]), p5, atr if np.isfinite(atr) else np.nan)
            if F is not None:
                i, st = at(F, u.sig); ok = i >= 0; j = np.maximum(i, 0)
                for c in READ + ["tod", "n_prior"]: x[c] = np.where(ok, F[c].to_numpy(float)[j], np.nan)
                x["stale_s"] = st
            else: x["no_bars"] = True
        out.append(x)
    return d, pd.concat(out)


def main():
    J, L, SC = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]); SC.mkdir(parents=True, exist_ok=True); end = os.environ.get("END", "2026-12-30"); only = [x for x in os.environ.get("ONLY", "").split(",") if x]
    t = trades(J, end, only); dd = daily(L); D = {(s, d): (a, b) for s, d, a, b in dd.itertuples(index=False)}; jobs = [(d, g[["symbol", "sig"]], L, {k: v for k, v in D.items() if k[1] == d}) for d, g in t.groupby("date")]
    W = int(os.environ.get("WORKERS", "2")); F, nofile = [], []
    if W > 1 and len(jobs) > 1:
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(W) as ex: res = list(ex.map(one_day, jobs))
    else: res = [one_day(j) for j in jobs]
    for d, x in res: nofile.append(d) if x is None else F.append(x)
    if not F: print("no bar files found for:", nofile); return
    t = t.join(pd.concat(F)); t["sig"] = t.sig.dt.tz_convert("UTC"); t.to_parquet(SC / "t3_entry.parquet", index=False)
    # coverage: readings only, nothing about outcomes
    t["pool"] = np.where(t.account == "Graveyard", "Live Graveyard", "Live"); nb = lambda g, c: int(g[c].fillna(False).astype(bool).sum())
    c = t.groupby("pool").apply(lambda g: pd.Series(dict(trades=len(g), sessions=g.date.nunique(), symbol_days=g.groupby(["symbol", "date"]).ngroups, no_bar_file=int(g.date.isin(nofile).sum()), no_bars=nb(g, "no_bars"), split_dropped=nb(g, "split"), no_daily_atr_with_bars=nb(g, "no_daily"),
        no_bar_ended_by_signal=int((g.tod.isna() & ~g.date.isin(nofile) & ~g.no_bars.fillna(False).astype(bool) & ~g.split.fillna(False).astype(bool)).sum()), bar_ended_at_or_before_0950=int((g.tod <= 950).sum()), bar_after_1500=int((g.tod > 1500).sum()),
        **{f"no_{k}": int(g[k].isna().sum()) for k in READ}, prior_bars_lt_60=int((g.n_prior < PRIOR5).sum()), stale_median_s=g.stale_s.median(), stale_p99_s=g.stale_s.quantile(.99), share_bar_older_5min=float((g.stale_s > 300).mean()))))
    c.T.to_csv(SC / "t3_entry_coverage.csv"); pd.set_option("display.width", 220); print(c.T.round(3).to_string()); print("days without a bar file:", nofile); print(t[READ].describe(percentiles=[.01, .5, .99]).round(4).T.to_string())
    print("bar end (hhmm) of the reading:", t.tod.describe(percentiles=[.01, .5, .99]).round(0).to_dict()); print("readings are inputs only: no R was read. CONFIGS scored by this command: 0")


def selftest():
    rng = np.random.default_rng(0); days = ["2026-03-02", "2026-03-03", "2026-03-04"]; M = {}
    for d in days:
        T = pd.date_range(f"{d} 09:30", periods=390, freq="1min", tz=NY); c = 50 * np.exp(np.cumsum(rng.normal(0, 8e-4, 390))); o = np.r_[c[0] * 1.001, c[:-1]]; keep = rng.random(390) > .03; keep[:25] = True
        M[d] = pd.DataFrame({"open": o, "high": np.maximum(o, c) * 1.0005, "low": np.minimum(o, c) * .9995, "close": c, "volume": rng.integers(100, 9000, 390).astype(float)}, index=T)[keep]
    from mcf.data.bars import resample
    d = days[2]; m1 = M[d]; p5 = pd.concat([resample(M[days[0]], "5min"), resample(M[days[1]], "5min")]); atr = 1.7; F = frame(m1, p5, atr)
    # hand re-computation with plain loops (no library code)
    h5 = pd.concat([p5.tail(60), resample(m1, "5min")]); C = h5.close.to_numpy(); n0 = 60; e9 = e21 = C[0]; ed = [0.0]
    for v in C[1:]: e9 += 2 / 10 * (v - e9); e21 += 2 / 22 * (v - e21); ed.append((e9 - e21) / e21 * 100)
    ed = np.array(ed); worst = 0.0; nchk = 0; d5 = resample(m1, "5min"); op = d5.open.iloc[0]; tod = F.tod.to_numpy(); p950 = m1.close[(m1.index.hour * 60 + m1.index.minute) < 590].iloc[-1]
    first = int(np.flatnonzero(tod == 950)[0])                                                # compute() sees the 09:50..15:00 bars only
    for i in range(len(F)):
        g = n0 + i; exp = {"emaDiff": ed[g], "sma20_slope_pct": (C[g - 19:g + 1].mean() / C[g - 24:g - 4].mean() - 1) * 100}
        inwin = 950 <= tod[i] <= 1500
        exp["fromOpen_atr"] = (C[g] - op) / atr if inwin else np.nan
        exp["slope6_atr"] = np.polyfit(np.arange(6), C[g - 5:g + 1], 1)[0] / atr if inwin and i - first >= 5 else np.nan
        exp["emaDiff_chg3"] = ed[g] - ed[g - 3] if inwin and i - first >= 3 else np.nan
        exp["a950_datr"] = (C[g] - p950) / atr if tod[i] > 950 else np.nan
        for k, v in exp.items():
            a = F[k].iloc[i]; assert (np.isnan(a) and np.isnan(v)) or abs(a - v) <= 2e-4 * max(1e-3, abs(v)) + 2e-6, (k, i, tod[i], a, v); worst = max(worst, 0 if np.isnan(v) else abs(a - v) / max(1e-3, abs(v))); nchk += 1
    assert abs(F.code_since950.iloc[first + 7] - (C[n0 + first + 7] - C[n0 + first]) / atr) < 1e-5 and len(d5) == 78, "all 78 five-minute buckets exist in the made-up day (first 25 minutes kept)"
    # bar choice: a signal exactly at a bar end uses that bar; one second earlier uses the bar before; before 09:35 nothing
    sg = pd.DatetimeIndex([pd.Timestamp(f"{d} {x}", tz=NY) for x in ("09:34:59", "09:35:00", "10:15:00", "10:14:59", "10:16:13", "12:03:40", "15:07:00")]).tz_convert("UTC"); i, st = at(F, sg)
    assert list(i) == [-1, 0, 8, 7, 8, 29, 66] and st[4] == 73 and st[2] == 0, (list(i), list(st))
    # no look-ahead: re-build from the 1-min bars that had ENDED by the signal (the live rule: a bucket counts when complete) -> the same reading
    n = 0
    for q in sg[1:]:
        cut = m1[m1.index + pd.Timedelta(minutes=1) <= q.tz_convert(NY)]; G = frame(cut, p5, atr); G = G[G.end <= q.tz_convert(NY)]; j, _ = at(F, pd.DatetimeIndex([q]))
        for k in READ:
            a, b = F[k].iloc[j[0]], G[k].iloc[-1]; assert (np.isnan(a) and np.isnan(b)) or a == b, (k, q, a, b); n += 1
    # no prior bars: the frame still builds (the EMAs start today, as the live frame without tail5) and says so
    F0 = frame(m1, None, atr); assert (F0.n_prior == 0).all() and np.isfinite(F0.emaDiff.iloc[-1]) and np.isnan(F0.sma20_slope_pct.iloc[10])
    print(f"t3_entry selftest ok: hand re-computation of the 6 readings on made-up bars ({nchk} cells, worst relative gap {worst:.1e} = float32 rounding in compute()), bar-choice rules, "
          f"no look-ahead ({n} comparisons, identical), frame without prior bars. No journal, no R.")


def cutcheck(L, nmax=40):
    """REAL bars, inputs only: for up to nmax symbol-days of LIVE, re-build the frame from the 1-min bars that had ended by each of 6 clock times and compare with the full-day frame"""
    dd = daily(L); D = {(s, d): a for s, d, a, b in dd.itertuples(index=False) if not b}; n = bad = k = 0
    for f1 in sorted((L / "m1").glob("*.parquet")):
        d = f1.stem; b1 = dict(tuple(pd.read_parquet(f1).groupby("symbol"))); f5 = L / "p5" / f1.name; b5 = dict(tuple(pd.read_parquet(f5).groupby("symbol"))) if f5.exists() else {}
        for s in sorted(b1)[: max(1, nmax // 3)]:
            atr = D.get((s, d), np.nan); m1 = bars(b1[s]); p5 = bars(b5[s]) if s in b5 else None; p5 = p5[p5.index.strftime("%Y-%m-%d") < d] if p5 is not None else None; F = frame(m1, p5, atr); k += 1
            for hm in ("09:50:20", "10:15:00", "10:16:40", "11:32:10", "13:00:00", "14:58:05"):
                q = pd.Timestamp(f"{d} {hm}", tz=NY); cut = m1[m1.index + pd.Timedelta(minutes=1) <= q]
                if cut.empty: continue
                G = frame(cut, p5, atr); G = G[G.end <= q]; j, _ = at(F, pd.DatetimeIndex([q]))
                if j[0] < 0 or G.empty: continue
                for c in READ:
                    a, b = F[c].iloc[j[0]], G[c].iloc[-1]; n += 1; bad += not ((np.isnan(a) and np.isnan(b)) or a == b)
    print(f"cut-off check on real bars: {k} symbol-days, {n} comparisons (6 readings x 6 signal times), {bad} differ. Inputs only, no R. CONFIGS scored by this command: 0"); assert bad == 0


if __name__ == "__main__":
    if "--selftest" in sys.argv: selftest()
    elif "--cutcheck" in sys.argv: cutcheck(Path(sys.argv[2]))
    elif len(sys.argv) < 4: sys.exit(__doc__)
    else: main()
