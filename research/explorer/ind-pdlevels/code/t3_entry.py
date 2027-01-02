"""I16 / T3 Live, step 2 (BLIND): the prior-day-level and round-number readings at entry for every closed Live trade (run kind "paper"), Graveyard included as its own account.
This script never reads R, P/L, exit or price columns of the journals: the SQL selects ids, setup, side, date, symbol and signal time only.
usage: MCF_ROOT=/home/user/mcf-code python t3_entry.py JOURNALS BARS1 LIVEBARS DAILY_RAW DAILY_SPLIT SCRATCH       env END=YYYY-MM-DD (default 2026-12-31)
Adapted from ../../ind-bb/code/t3_entry.py (I14). Anchoring (PREREG.md "T3", ONE form only):
  M = the LAST COMPLETE MINUTE before the signal (minute m covers 09:30 + m .. + m + 1 min; M = floor(seconds since 09:30 / 60) - 1, capped at the session's last minute).
  close = the close of the last 5-minute bar (09:30 grid) complete at minute M: bar j = (M + 1) div 5 - 1 (needs a signal from 09:35). A bar without a trade takes the previous
  close (counted); bars before the name's first trade of the day give no reading.
  PDH / PDL = high / low of the last DAILY bar before the session, ATR = plain mean of the true range of the 14 daily bars before the session (mcf/features.py `atr`: rolling 14,
  so 15 daily bars are needed), from Alpaca 1Day SIP bars, split-adjusted: what mcf/data/priors.py `_daily_part` gives the live code as `prev_high`, `prev_low`, `atr`.
  The last daily bar must be the session before the trade's day (else "stale prior bar": missing, counted).
Price basis: the 200 names' minute bars on disk are split-adjusted, the minute bars fetched for the other symbols are raw. k = raw / split-adjusted daily close of the trade's own day
= the split factor still to come after that day. PREREG: symbol-days changed by a later split are DROPPED and counted (|k - 1| > 0.1%); for all others both bases are the traded
price, so the cents of the round-number reading are the real ones.
Readings (stored UNSIGNED; t3_live.py turns them to the trade's side):
  dist_pdh_atr   (PDH - close) / ATR          the code's column (mcf/strategies/setups.py:568)
  dist_pdl_atr   (close - PDL) / ATR          the code's column
  pd_pos         (close - PDL) / (PDH - PDL), capped at -5 / +6 (pdlib's cap); PDH > PDL needed
  dist_round_atr |close - nearest step| / ATR, step $5 at >= $100, $1 at >= $20, $0.50 below (setup_lab.extra_features)
  pd_zone        +2 close above PDH / +1 upper half of yesterday's range (the middle counts as upper) / -1 lower half / -2 below PDL (pdlib's rule)
Input-against-input check (no outcome): for the 200 names, the prior session's RTH high / low from the 1-min bars on disk (Hunch's form, used in T1 / T2 / T4) against the daily bar's.
writes SCRATCH/t3_entry.parquet and SCRATCH/t3_entry_coverage.csv.      Educational only - not financial advice."""
import glob, os, sqlite3, sys, warnings
from pathlib import Path
import numpy as np, pandas as pd
warnings.simplefilter("ignore"); sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.path.insert(0, os.environ.get("MCF_ROOT", "/home/user/MCF"))
READ = ["dist_pdh_atr", "dist_pdl_atr", "pd_pos", "dist_round_atr", "pd_zone"]
A = "2026-10-06"; NY = "America/New_York"
NAME = {"mcf-data": "Testing H", "mcf-data-testing": "Testing G", "mcf-data-testing2": "Testing A", "mcf-data-explore1": "Testing B", "mcf-data-livelab": "Testing C", "mcf-data-testingd": "Testing D", "mcf-data-testinge": "Testing E",
        "mcf-data-testingf": "Testing F", "mcf-data-gen": "Setup Generator", "mcf-data-graveyard": "Graveyard"}
SQL = "select t.id, t.symbol, t.strategy as setup, t.side, t.date, t.signal_time from trades t join runs r on r.id = t.run_id where r.kind = 'paper' and t.exit_time is not null"    # no R, no P/L, no prices
NAN = float("nan")


def minute_close(m1, lim):
    """one symbol-day's 1-min bars (ET index) -> close array of length lim (minutes since 09:30), NaN where the minute had no trade"""
    mi = np.asarray(m1.index.hour * 60 + m1.index.minute - 570); k = (mi >= 0) & (mi < lim); a = np.full(lim, np.nan); a[mi[k]] = m1["close"].to_numpy(float)[k]; return a
def levels(h, l, c):
    """(PDH, PDL, ATR) from the daily bars BEFORE the session (oldest first; the last 15 are used), as mcf/data/priors.py + mcf/features.atr; None if fewer than 15"""
    if len(c) < 15: return None
    h, l, c = h[-15:], l[-15:], c[-15:]; pc = c[:-1]; tr = np.maximum(h[1:] - l[1:], np.maximum(np.abs(h[1:] - pc), np.abs(l[1:] - pc))); return float(h[-1]), float(l[-1]), float(tr.mean())
def cell(px, pdh, pdl, atr):
    """the 5 readings for a close px (same formulas as the code / pdlib; plain arithmetic)"""
    o = dict.fromkeys(READ, NAN)
    if not (np.isfinite(px) and np.isfinite(atr) and atr > 0): return o
    o["dist_pdh_atr"] = (pdh - px) / atr; o["dist_pdl_atr"] = (px - pdl) / atr
    step = 5.0 if px >= 100 else 1.0 if px >= 20 else 0.5; o["dist_round_atr"] = abs(px - np.round(px / step) * step) / atr
    if pdh > pdl: p = (px - pdl) / (pdh - pdl); o["pd_pos"] = float(np.clip(p, -5, 6)); o["pd_zone"] = 2.0 if px > pdh else -2.0 if px < pdl else 1.0 if p >= 0.5 else -1.0
    return o


if __name__ == "__main__":
    from mcf.data.bars import close_min
    J, B1, LB, DAILY, DSPLIT, SC = (Path(a) for a in sys.argv[1:7]); SC.mkdir(parents=True, exist_ok=True); end = os.environ.get("END", "2026-12-31"); P = []
    for f in sorted(glob.glob(str(J / "*.db")) + glob.glob(str(J / "graveyard" / "*.db"))):
        c = sqlite3.connect(f"file:{f}?mode=ro", uri=True); q = pd.read_sql(SQL, c); c.close(); q.insert(0, "account", NAME[Path(f).stem]); P.append(q)
    t = pd.concat(P, ignore_index=True); t["date"] = t.date.str[:10]; n = len(t); out = int((~t.date.between(A, end)).sum()); t = t[t.date.between(A, end)].reset_index(drop=True); assert t.date.min() > "2025-02-28"
    t["side"] = t.side.map({"long": 1, "short": -1, "buy": 1, "sell": -1, 1: 1, -1: -1}).astype(int) if t.side.dtype == object else t.side.astype(int)
    t["sig"] = pd.to_datetime(t.signal_time, utc=True, format="mixed"); print(f"closed Live trades {n} | outside {A}..{end}: {out} | kept {len(t)} ({(t.account == 'Graveyard').sum()} Graveyard), sessions {t.date.nunique()}, no signal time {int(t.sig.isna().sum())}")
    lim = {d: close_min(d) - 570 for d in sorted(t.date.unique())}; d0 = t.date.map(lambda d: pd.Timestamp(d + " 09:30", tz=NY)); t["sec"] = (t.sig.dt.tz_convert(NY) - d0).dt.total_seconds()
    t["M"] = np.minimum(np.floor(t.sec / 60).astype(int) - 1, t.date.map(lim) - 1); t["j5"] = (t.M + 1) // 5 - 1
    have = {p.stem for p in B1.glob("*.parquet")}; t["in200"] = t.symbol.isin(have)
    cal = sorted(set(pd.read_parquet(B1 / "SPY.parquet", columns=["close"]).index.strftime("%Y-%m-%d"))); prv = dict(zip(cal[1:], cal[:-1]))
    dl = pd.read_parquet(DSPLIT).merge(pd.read_parquet(DAILY)[["symbol", "date", "c"]], on=["symbol", "date"], suffixes=("", "_raw")); assert dl.date.min() > "2025-02-28"
    dl = {s: tuple(g[x].to_numpy() if x == "date" else g[x].to_numpy(float) for x in ("date", "h", "l", "c", "c_raw")) for s, g in dl.sort_values("date").groupby("symbol")}
    def prior(s, d):
        """(PDH, PDL, ATR, why) from the split-adjusted daily bars before d"""
        if s not in dl: return None, "no daily bars for the symbol"
        dd, h, l, c, cr = dl[s]; k = np.searchsorted(dd, d)
        if k >= len(dd) or dd[k] != d: return None, "no daily bar on the trade's day (split basis unknown)"
        if abs(cr[k] / c[k] - 1) > 1e-3: return None, "symbol-day changed by a later split (dropped, PREREG)"
        if k < 15: return None, "fewer than 15 daily bars before the session"
        if dd[k - 1] != prv[d]: return None, "stale prior daily bar"
        return levels(h[:k], l[:k], c[:k]), ""
    def load(d):
        f = LB / f"{d}.parquet"
        if not f.exists(): return {}
        L = pd.read_parquet(f).rename(columns=dict(o="open", h="high", l="low", c="close", v="volume")); return {s: g.set_index("t").drop(columns="symbol") for s, g in L.groupby("symbol", sort=False)}
    lo = pd.Timestamp(prv[A], tz=NY); hi = pd.Timestamp(end, tz=NY) + pd.Timedelta(days=1); B = {}
    for s in sorted(set(t.symbol[t.in200])): m = pd.read_parquet(B1 / f"{s}.parquet", filters=[("t", ">=", lo), ("t", "<", hi)]); B[s] = dict(tuple(m.groupby(m.index.strftime("%Y-%m-%d"))))
    rows = []; chk = []
    for d, g in t.groupby("date"):
        T = load(d)
        for s, gs in g.groupby("symbol"):
            m1 = B[s].get(d) if s in B else T.get(s)
            if m1 is None or not len(m1): continue
            mc = minute_close(m1, lim[d]); first = int(np.flatnonzero(np.isfinite(mc))[0]) if np.isfinite(mc).any() else 10 ** 6; lv, why = prior(s, d)
            if lv is not None and s in B and B[s].get(prv[d]) is not None:                       # input against input: RTH 1-min levels of the prior session (Hunch's form)
                p = B[s][prv[d]]; mi = p.index.hour * 60 + p.index.minute - 570; p = p[(mi >= 0) & (mi < close_min(prv[d]) - 570)]
                if len(p): chk.append(dict(symbol=s, date=d, dh=(lv[0] - p.high.max()) / lv[2], dl=(lv[1] - p.low.min()) / lv[2]))
            for j in sorted(set(gs.j5)):
                if j < 0: continue
                e = 5 * (j + 1); w = mc[:e]; ok = np.isfinite(w); px = w[ok][-1] if ok.any() else NAN
                r = dict(symbol=s, date=d, j5=j, first_min=first, why_levels=why, bar_no_trade=int(not np.isfinite(mc[e - 5:e]).any()), close5=px, pdh=NAN, pdl=NAN, atr_d=NAN, **dict.fromkeys(READ, NAN))
                if lv is not None: r.update(pdh=lv[0], pdl=lv[1], atr_d=lv[2], **cell(px, *lv))
                rows.append(r)
        print(d, len(g), "trades", flush=True)
    F = pd.DataFrame(rows); t = t.merge(F, on=["symbol", "date", "j5"], how="left", validate="m:1")
    t["why_missing"] = np.where(t.j5 < 0, "signal before the first 5-min bar closed (09:35)", np.where(t.first_min.isna(), "no 1-min bars for the symbol-day", np.where(t.first_min > 5 * (t.j5 + 1) - 1, "name had not traded yet by that bar", t.why_levels.fillna(""))))
    t = t.drop(columns=["signal_time", "why_levels"]); t.to_parquet(SC / "t3_entry.parquet", index=False); t["pool"] = np.where(t.account == "Graveyard", "Live Graveyard", "Live")
    c = t.groupby("pool").apply(lambda g: pd.Series(dict(trades=len(g), sessions=g.date.nunique(), symbols=g.symbol.nunique(), symbol_days=g.groupby(["symbol", "date"]).ngroups, trades_on_the_200_names=int(g.in200.sum()),
        **{"dropped: " + w: int((g.why_missing == w).sum()) for w in sorted(set(t.why_missing) - {""})}, **{f"no_{r}": int(g[r].isna().sum()) for r in READ}, reading_bar_had_no_trade=int((g.bar_no_trade == 1).sum()),
        distinct_symbol_date_bar=g.groupby(["symbol", "date", "j5"]).ngroups, long_share=float((g.side == 1).mean()), beyond_the_level_ahead=float((np.where(g.side == 1, g.dist_pdh_atr, g.dist_pdl_atr) < 0).mean()), outside_yesterdays_range=float((g.pd_zone.abs() == 2).sum() / max(g.pd_zone.notna().sum(), 1)))))
    c.T.to_csv(SC / "t3_entry_coverage.csv"); pd.set_option("display.width", 220); print(c.T.round(3).to_string()); print(t[READ + ["atr_d"]].describe(percentiles=[.01, .25, .5, .75, .99]).round(4).T.to_string())
    t["room"] = np.where(t.side == 1, t.dist_pdh_atr, t.dist_pdl_atr); t["pos_side"] = t.side * (t.pd_pos - .5); t["zone_side"] = t.side * t.pd_zone
    print("side-turned readings (room ahead = long: dist_pdh_atr, short: dist_pdl_atr; pos_side = side x (pd_pos - 0.5)):"); print(t[["room", "pos_side"]].describe(percentiles=[.01, .25, .5, .75, .99]).round(4).T.to_string())
    print("zone turned to the trade's side (+2 beyond the level ahead, +1 near half, -1 far half, -2 beyond the level behind), share of trades:", t.zone_side.value_counts(normalize=True).sort_index().round(4).to_dict())
    print("seconds from the 5-min bar's end to the signal:", (t.sec - (t.j5 + 1) * 300).describe(percentiles=[.5, .9, .99]).round(0).to_dict()); print("minute M:", t.M.describe(percentiles=[.01, .5, .99]).round(0).to_dict())
    print("correlation of the readings (unsigned):"); print(t[READ].corr().round(3).to_string()); print("correlation room ahead vs pos_side:", round(float(t[["room", "pos_side"]].corr().iloc[0, 1]), 3))
    K = pd.DataFrame(chk)
    if len(K):
        for x, nm in (("dh", "prior-day HIGH"), ("dl", "prior-day LOW")): a = K[x].abs(); print(f"input check {nm}, daily bar minus the prior session's RTH 1-min bars, in daily ATRs ({len(K)} symbol-days on the 200 names): median |diff| {a.median():.5f}, 90% {a.quantile(.9):.4f}, 99% {a.quantile(.99):.4f}, max {a.max():.3f}, share above 0.02 ATR {float((a > .02).mean()):.4f}, share above 0.10 ATR {float((a > .10).mean()):.4f}, daily wider {float((K[x] > 1e-9).mean() if x == 'dh' else (K[x] < -1e-9).mean()):.4f}")
