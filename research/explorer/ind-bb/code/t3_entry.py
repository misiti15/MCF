"""I14 / T3 Live, step 2 (BLIND): the Bollinger / z-score readings at entry for every closed Live trade (run kind "paper"), Graveyard included as its own account.
This script never reads R, P/L, exit or price columns of the journals: the SQL selects ids, setup, side, date, symbol and signal time only.
usage: MCF_ROOT=/home/user/MCF python t3_entry.py JOURNALS BARS1 LIVEBARS PREVBARS DAILY_RAW DAILY_SPLIT SCRATCH [PACK]       env END=YYYY-MM-DD (default 2026-12-31)
Adapted from ../../ind-micro/code/t3_entry.py (I12). What differs is the bar anchoring, fixed in PREREG.md "Critic review" point 7 (one form only):
  M = the LAST COMPLETE MINUTE before the signal (minute m covers 09:30 + m .. + m + 1 min; M = floor(seconds since 09:30 / 60) - 1, capped at the session's last minute).
  3-min bars are stepped BACK from M inside the session: bar k covers minutes r0 + 3k .. r0 + 3k + 2 with r0 = (M + 1) mod 3, so the leading 0-2 minutes (a part-bar) are dropped
  and the newest bar ends at M. A bar without a trade takes the previous close (Hunch's fill); bars BEFORE the name's first trade of the day are dropped, not back-filled
  (Hunch back-fills them; a back-filled close is a later price, so it is left out here).
Readings, the SAME formulas as bblib.py (`bb_feats`), at the newest bar:
  bb_z20     (close - mean) / population sd of the last 20 stepped bars (>= 7), sd > 1e-9, clipped +-8                                   [primary]
  bb_z12_5m  the code's z12: 12 five-minute closes on the 09:30 grid (in-day, forward-filled), read at the last 5-min bar complete at minute M
             (j = (M + 1) div 5 - 1; needs all 12, so it exists from 10:30), clipped +-8                                                   [primary]
  bb_width20 4 x sd20 / close in bp / Hunch's bar sigma (sqrt of the EWM, span 60, of squared 3-min log returns in bp, >= 5 returns, floor 1)
  bb_squeeze log(sd20 / its mean over the stepped bars so far today), clipped +-5
  kc_z20     (close - in-day EMA20 of the stepped closes, >= 7) / 3-min Wilder ATR(14), clipped +-20
  bb_z20d    (price - mean) / sd of the prior 19 DAILY closes and the price at minute M, clipped +-8
Carry-over (as in bblib: the bar sigma and the ATR run on from earlier sessions): the PREVIOUS session's Hunch 3-min bars (09:30 grid, mcf.hunch.data.bars3) are put in front of
today's stepped bars for the sigma and the ATR only (returns never cross the day boundary; the ATR's true range does, as in Hunch). bblib carries the whole history; one session
is 130 bars, after which the weight left on older bars is about 1% (sigma, at the open) and 0.01% (ATR). No previous session on disk -> in-day only (counted).
Daily closes for bb_z20d: Alpaca 1Day bars (SIP) for every traded symbol, the 19 sessions before the trade's day (a name with fewer than 19 daily bars there = missing).
Price basis (found in the first blind run, fixed before any R was loaded): the 200 names' 1-min bars on disk are SPLIT-ADJUSTED, the minute bars fetched for the other symbols
are RAW. So the prior closes are the split-adjusted daily closes, times k: k = 1 for the 200 names; k = raw / adjusted daily close of the trade's own day for the others (the
split factor still to come after that day; a ratio of two closes of the same bar, so no price information). Both sides of the z-score are then on one basis, also when a split
falls inside the 19 sessions (counted as `split_in_window`). A first version with raw daily closes and a "40% jump = missing" guard was dropped for this exact form.
bblib uses the last 1-min close of each session instead of the official close (no closing auction), so the two differ slightly; the pack check prints by how much.
Readings are stored UNSIGNED; t3_live.py multiplies the signed ones by the side.
PACK given: input-against-input check on Hunch's 200 names for trades whose minute M ends a Hunch bar ((M + 1) mod 3 = 0, b = (M + 1) / 3 - 1 in 6..126): the reading here
against the pack's own cell. No outcome is read.
writes SCRATCH/t3_entry.parquet and SCRATCH/t3_entry_coverage.csv.      Educational only - not financial advice."""
import glob, os, sqlite3, sys, json, warnings
from pathlib import Path
import numpy as np, pandas as pd
warnings.simplefilter("ignore"); sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.path.insert(0, os.environ.get("MCF_ROOT", "/home/user/MCF"))
READ = ["bb_z20", "bb_z12_5m", "bb_width20", "bb_squeeze", "kc_z20", "bb_z20d"]; PRIM = READ[:2]; SIGNED = ["bb_z20", "bb_z12_5m", "kc_z20", "bb_z20d"]
A = "2026-10-06"; NY = "America/New_York"
NAME = {"mcf-data": "Testing H", "mcf-data-testing": "Testing G", "mcf-data-testing2": "Testing A", "mcf-data-explore1": "Testing B", "mcf-data-livelab": "Testing C", "mcf-data-testingd": "Testing D", "mcf-data-testinge": "Testing E",
        "mcf-data-testingf": "Testing F", "mcf-data-gen": "Setup Generator", "mcf-data-graveyard": "Graveyard"}
SQL = "select t.id, t.symbol, t.strategy as setup, t.side, t.date, t.signal_time from trades t join runs r on r.id = t.run_id where r.kind = 'paper' and t.exit_time is not null"    # no R, no P/L, no prices
NAN = float("nan")


def minute_arrays(m1, lim):
    """one symbol-day's 1-min bars (ET index) -> (o, h, l, c) arrays of length lim (minutes since 09:30), NaN where the minute had no trade"""
    mi = np.asarray(m1.index.hour * 60 + m1.index.minute - 570); k = (mi >= 0) & (mi < lim); out = []
    for col in ("open", "high", "low", "close"): a = np.full(lim, np.nan); a[mi[k]] = m1[col].to_numpy(float)[k]; out.append(a)
    return out
def stepped(o, h, l, c, M):
    """3-min bars stepped back from minute M (newest ends at M), leading part-bar dropped, no-trade bars forward-filled, bars before the first trade dropped -> (h, l, c, filled_last)"""
    nb = (M + 1) // 3; r0 = (M + 1) % 3
    if nb < 1: return None
    H, L, C = (x[r0:M + 1].reshape(nb, 3) for x in (h, l, c)); cl = np.where(np.isfinite(C[:, 2]), C[:, 2], np.where(np.isfinite(C[:, 1]), C[:, 1], C[:, 0]))
    hh, ll = np.fmax.reduce(H, axis=1), np.fmin.reduce(L, axis=1); filled = ~np.isfinite(cl); cl = pd.Series(cl).ffill().to_numpy(); hh = np.where(filled, cl, hh); ll = np.where(filled, cl, ll); ok = np.isfinite(cl)
    if not ok.any(): return None
    return hh[ok], ll[ok], cl[ok], bool(filled[-1])
def sigma(r):
    """Hunch v2's bar sigma at the last bar: sqrt(EWM span 60 of r^2), NaN ignored, >= 5 returns, floor 1 (bblib.bb_feats)"""
    r = r[np.isfinite(r)]
    if len(r) < 5: return NAN
    w = (1 - 2 / 61) ** np.arange(len(r) - 1, -1, -1); return max(float(np.sqrt((w * r * r).sum() / w.sum())), 1.0)
def wilder(tr, n=14):
    if len(tr) < n: return NAN
    return float(pd.Series(tr).ewm(alpha=1.0 / n, adjust=False, min_periods=n).mean().iloc[-1])
def cell(mo, M, prev, dprev):
    """the 6 readings at minute M. mo = today's minute arrays; prev = (h, l, c) of the previous session's Hunch 3-min bars or None; dprev = the 19 prior daily closes or None"""
    o = dict.fromkeys(READ, NAN); o.update(nbars=0, filled_last=0, no_prev=int(prev is None)); m_o, m_h, m_l, m_c = mo
    s = stepped(m_o, m_h, m_l, m_c, M)
    if s is not None:
        h, l, c, fl = s; n = len(c); o.update(nbars=n, filled_last=int(fl)); px = c[-1]
        sd = pd.Series(c).rolling(20, min_periods=7).std(ddof=0); sd = sd.where(sd > 1e-9); sd20 = sd.iloc[-1]
        if np.isfinite(sd20):
            o["bb_z20"] = float(np.clip((px - c[-20:].mean()) / sd20, -8, 8)); o["bb_squeeze"] = float(np.clip(np.log(sd20 / sd.expanding().mean().iloc[-1]), -5, 5))
            r = np.r_[np.nan, np.diff(np.log(c))] * 1e4
            if prev is not None: r = np.r_[np.nan, np.diff(np.log(prev[2])) * 1e4, r]
            o["bb_width20"] = 4 * sd20 / px * 1e4 / sigma(r)
        if n >= 7:
            H, L, C = (np.r_[prev[i], x] for i, x in enumerate((h, l, c))) if prev is not None else (h, l, c); pc = np.r_[np.nan, C[:-1]]; tr = np.fmax(H - L, np.fmax(np.abs(H - pc), np.abs(L - pc))); atr = wilder(tr)
            if np.isfinite(atr) and atr > 0: o["kc_z20"] = float(np.clip((px - pd.Series(c).ewm(span=20, min_periods=7).mean().iloc[-1]) / atr, -20, 20))
        if dprev is not None:
            v = np.r_[dprev, px]; mean = v.mean(); var = max((v * v).mean() - mean * mean, 0)
            if var > 1e-12: o["bb_z20d"] = float(np.clip((px - mean) / np.sqrt(var), -8, 8))
    j = (M + 1) // 5 - 1
    if j >= 11:
        C5 = m_c[:5 * (j + 1)].reshape(j + 1, 5); c5 = np.full(j + 1, np.nan)
        for q in range(5): c5 = np.where(np.isfinite(C5[:, q]), C5[:, q], c5)
        w = pd.Series(c5).ffill().to_numpy()[-12:]
        if np.isfinite(w).all() and w.std() > 1e-9: o["bb_z12_5m"] = float(np.clip((w[-1] - w.mean()) / w.std(), -8, 8))
    return o


if __name__ == "__main__":
    from mcf.hunch import data as D
    from mcf.data.bars import close_min
    J, B1, LB, PB, DAILY, DSPLIT, SC = (Path(a) for a in sys.argv[1:8]); PK = Path(sys.argv[8]) if len(sys.argv) > 8 else None; SC.mkdir(parents=True, exist_ok=True); end = os.environ.get("END", "2026-12-31"); P = []
    for f in sorted(glob.glob(str(J / "*.db")) + glob.glob(str(J / "graveyard" / "*.db"))):
        c = sqlite3.connect(f"file:{f}?mode=ro", uri=True); q = pd.read_sql(SQL, c); c.close(); q.insert(0, "account", NAME[Path(f).stem]); P.append(q)
    t = pd.concat(P, ignore_index=True); t["date"] = t.date.str[:10]; n = len(t); out = int((~t.date.between(A, end)).sum()); t = t[t.date.between(A, end)].reset_index(drop=True); assert t.date.min() > "2025-02-28"
    t["side"] = t.side.map({"long": 1, "short": -1, "buy": 1, "sell": -1, 1: 1, -1: -1}).astype(int) if t.side.dtype == object else t.side.astype(int)
    t["sig"] = pd.to_datetime(t.signal_time, utc=True, format="mixed"); print(f"closed Live trades {n} | outside {A}..{end}: {out} | kept {len(t)} ({(t.account == 'Graveyard').sum()} Graveyard), sessions {t.date.nunique()}, no signal time {int(t.sig.isna().sum())}")
    lim = {d: close_min(d) - 570 for d in sorted(t.date.unique())}; d0 = t.date.map(lambda d: pd.Timestamp(d + " 09:30", tz=NY)); t["sec"] = (t.sig.dt.tz_convert(NY) - d0).dt.total_seconds()
    t["M"] = np.minimum(np.floor(t.sec / 60).astype(int) - 1, t.date.map(lim) - 1)
    have = {p.stem for p in B1.glob("*.parquet")}; t["in200"] = t.symbol.isin(have)
    cal = sorted(set(pd.read_parquet(B1 / "SPY.parquet", columns=["close"]).index.strftime("%Y-%m-%d"))); prv = dict(zip(cal[1:], cal[:-1])); ci = {d: i for i, d in enumerate(cal)}
    dl = pd.read_parquet(DSPLIT).merge(pd.read_parquet(DAILY), on=["symbol", "date"], suffixes=("", "_raw")); assert dl.date.min() > "2025-02-28"; dl = {s: (g.date.to_numpy(), g.c.to_numpy(float), g.c_raw.to_numpy(float)) for s, g in dl.sort_values("date").groupby("symbol")}
    def dprev(s, d, adjusted):
        """(the 19 prior daily closes on the basis of the day's minute bars, 1 if a split falls inside the window) or (None, 0)"""
        if s not in dl: return None, 0
        dd, cc, cr = dl[s]; k = np.searchsorted(dd, d)          # rows strictly before d
        if k < 19 or ci[d] - ci.get(dd[k - 19], -99) != 19: return None, 0      # exactly the 19 sessions before d
        if k >= len(dd) or dd[k] != d: return None, 0            # the day's own daily bar is needed for the basis
        q = cr[k - 19:k + 1] / cc[k - 19:k + 1]; sw = int(q.max() / q.min() > 1.001)
        return cc[k - 19:k] * (1.0 if adjusted else q[-1]), sw
    def load(dirs, d):
        fs = [x / f"{d}.parquet" for x in dirs if (x / f"{d}.parquet").exists()]
        if not fs: return {}
        L = pd.concat([pd.read_parquet(f) for f in fs], ignore_index=True).rename(columns=dict(o="open", h="high", l="low", c="close", v="volume")); return {s: g.set_index("t").drop(columns="symbol") for s, g in L.groupby("symbol", sort=False)}
    lo = pd.Timestamp(prv[A], tz=NY); hi = pd.Timestamp(end, tz=NY) + pd.Timedelta(days=1); B = {}
    for s in sorted(set(t.symbol[t.in200])): m = pd.read_parquet(B1 / f"{s}.parquet", filters=[("t", ">=", lo), ("t", "<", hi)]); B[s] = dict(tuple(m.groupby(m.index.strftime("%Y-%m-%d"))))
    rows = []; nprev = 0
    for d, g in t.groupby("date"):
        T = load([LB], d); Pv = load([LB, PB], prv[d]); pd_ = prv[d]
        for s, gs in g.groupby("symbol"):
            m1 = B[s].get(d) if s in B else T.get(s); mp = B[s].get(pd_) if s in B else Pv.get(s)
            if m1 is None or not len(m1): continue
            mo = minute_arrays(m1, lim[d]); prev = None
            if mp is not None and len(mp):
                b3 = D.bars3(mp.astype(float).sort_index(), close_for=close_min); prev = (b3.h.to_numpy(float), b3.l.to_numpy(float), b3.c.to_numpy(float))
            dp, sw = dprev(s, d, s in B); first = int(np.flatnonzero(np.isfinite(mo[3]))[0]) if np.isfinite(mo[3]).any() else 10 ** 6
            for M in sorted(set(gs.M)):
                if M < 2: continue
                rows.append(dict(symbol=s, date=d, M=M, first_min=first, split_in_window=sw, **cell(mo, M, prev, dp)))
        print(d, len(g), "trades", flush=True)
    F = pd.DataFrame(rows); t = t.merge(F, on=["symbol", "date", "M"], how="left", validate="m:1")
    t["why_missing"] = np.where(t.M < 2, "signal before the first 3-min bar closed (09:33)", np.where(t.first_min.isna(), "no 1-min bars for the symbol-day", np.where(t.first_min > t.M, "name had not traded yet by that minute", "")))
    t = t.drop(columns="signal_time"); t.to_parquet(SC / "t3_entry.parquet", index=False); t["pool"] = np.where(t.account == "Graveyard", "Live Graveyard", "Live")
    c = t.groupby("pool").apply(lambda g: pd.Series(dict(trades=len(g), sessions=g.date.nunique(), symbols=g.symbol.nunique(), symbol_days=g.groupby(["symbol", "date"]).ngroups, trades_on_the_200_names=int(g.in200.sum()),
        dropped_signal_before_0933=int((g.M < 2).sum()), dropped_no_bars=int(g.why_missing.str.startswith("no 1-min").sum()), dropped_not_traded_yet=int(g.why_missing.str.startswith("name had").sum()),
        **{f"no_{r}": int(g[r].isna().sum()) for r in READ}, signal_before_1030=int((g.M < 59).sum()), reading_bar_had_no_trade=int((g.filled_last == 1).sum()), no_previous_session_bars=int((g.no_prev == 1).sum()), split_in_daily_window=int((g.split_in_window == 1).sum()),
        fewer_than_20_bars=int((g.nbars < 20).sum()), distinct_symbol_date_minute=g.groupby(["symbol", "date", "M"]).ngroups, long_share=float((g.side == 1).mean()))))
    c.T.to_csv(SC / "t3_entry_coverage.csv"); pd.set_option("display.width", 220); print(c.T.round(3).to_string()); print(t[READ].describe(percentiles=[.01, .25, .5, .75, .99]).round(4).T.to_string())
    print("side x reading (signed ones):"); print((t[SIGNED].mul(t.side, axis=0)).describe(percentiles=[.01, .25, .5, .75, .99]).round(4).T.to_string())
    print("seconds from the last complete minute's end to the signal:", (t.sec - (t.M + 1) * 60).describe(percentiles=[.5, .9, .99]).round(0).to_dict()); print("minute M:", t.M.describe(percentiles=[.01, .5, .99]).round(0).to_dict())
    print("minutes from the 5-min bar used by bb_z12_5m to M:", ((t.M + 1) % 5).value_counts().sort_index().to_dict()); print("correlation of the readings (unsigned):"); print(t[READ].corr().round(3).to_string())
    if PK is not None:                                                    # input against input: the pack's own cells where minute M ends a Hunch bar
        m = json.load(open(PK / "meta.json")); di = {d: i for i, d in enumerate(m["dates"])}; si = {s: i for i, s in enumerate(m["symbols"])}; g0 = m["g0"]
        u = t[t.in200 & t.date.isin(di) & ((t.M + 1) % 3 == 0) & (t.why_missing == "")].copy(); u["b"] = (u.M + 1) // 3 - 1; u = u[u.b.between(g0, g0 + 120)].drop_duplicates(["symbol", "date", "b"]); i = u.date.map(di).to_numpy(); j = (u.b - g0).to_numpy(); k = u.symbol.map(si).to_numpy()
        for r in READ:
            a = np.load(PK / f"{r}.npy", mmap_mode="r"); p = np.asarray(a[i, j, k], float); x = u[r].to_numpy(float); ok = np.isfinite(p) & np.isfinite(x); dd = np.abs(p - x)[ok]; rel = dd / np.maximum(np.abs(p[ok]), 0.05)
            print(f"pack check {r}: cells {len(u)}, both present {int(ok.sum())}, median abs diff {np.median(dd):.5f}, 99% abs diff {np.quantile(dd, .99):.4f}, max abs diff {dd.max():.4f}, cells differing by > 2% (and > 0.02): {int(((rel > .02) & (dd > .02)).sum())}, correlation {np.corrcoef(p[ok], x[ok])[0, 1]:.5f}, missing here only {int((np.isfinite(p) & ~np.isfinite(x)).sum())}, missing in the pack only {int((~np.isfinite(p) & np.isfinite(x)).sum())}")
