"""B23 step 2: bars for the lock-up event study. AFTER-HOURS ONLY (lib.get refuses every request in market hours unless slow mode
is on), GET only, raw SIP, locked block refused (lib.guard / guard_intraday) and every stored date re-checked. 16 parallel streams.
Nothing is scored here: the files hold bars / half-spreads only.

  python s2_bars.py est        no requests: counts the jobs and prints the request estimate
  python s2_bars.py daily      daily bars, raw + split-adjusted, for every candidate run (event classes + uplist_like) from its first
                               bar through session +260, keyed by (ticker, run); plus SPY                    -> daily.parquet
  python s2_bars.py minute     1-minute raw bars 09:30-16:00 ET for each event over sessions -25..+8 around its lock-up day (own-control
                               days and the event days). Once s3_match.py inputs has run, only events that pass the D-11
                               eligibility rule (and are not dropped) are pulled                             -> m1/<sym>_<seg>_<lockday>.npz
  python s2_bars.py extra      windows written by s3_match.py match (matched controls D-3..D+9, placebo days fake D-10..D+4)
                                                                                                             -> m1x/<sym>_<seg>_<d0>_<d1>.npz
  python s2_bars.py index      SPY 1-minute raw bars for every session any window needs (10 sessions a request) -> idx/<session>.npz
  python s2_bars.py quotes     half-spread sample: 360 symbol-days x (09:50, 15:55), first 10 seconds of SIP quotes -> quotes.parquet
  python s2_bars.py selftest   no requests: minute grid (daylight-saving change, pre-market bars), guards, session batching

Every step is checkpointed: a finished file / part is skipped on restart.
Tickers are requested with asof = the listing day (minute, quotes) or the listing month-end (daily): Alpaca then follows a later
ticker change of the same company (checked 2026-12-31: ZI as of 2020-06-30 returns ZoomInfo's 2026 bars although it trades as GTM now).
npz layout: days (S,), half (S,) bool = early-close session, x float32 (S, 7, 390) = o, h, l, c, v, n, vw per minute from 09:30 ET;
NaN = no trade in that minute. On half days the grid still holds post-13:00 prints: score.py blanks them and never trades a half day.
Educational only - not financial advice."""
import glob, os, sys, time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
import numpy as np, pandas as pd, lib

D = lib.D; F = "ohlcvn"; LO, HI = -25, 8; NEED_LO = -32; DAILY_CLS = ["ipo", "ipo_unconfirmed", "direct", "despac", "uplist_like"]; NDAY = 260
DCOL = ["sym", "seg", "day", "o", "h", "l", "c", "v", "ro", "rh", "rl", "rc", "rv", "n", "vw"]
QCOL = ["sym", "seg", "day", "which", "hs", "nq"]


def grid(rows, days):
    """1-minute bar rows of one ticker -> (len(days), 7, 390). Bars outside 09:30-15:59 ET, outside `days` or without volume are dropped."""
    x = np.full((len(days), 7, 390), np.nan, np.float32); rows = lib.live(rows)
    if not rows: return x
    t = pd.to_datetime([b["t"] for b in rows], utc=True).tz_convert("America/New_York"); ix = {d: i for i, d in enumerate(days)}
    di = np.array([ix.get(d, -1) for d in t.strftime("%Y-%m-%d")]); mi = np.asarray(t.hour * 60 + t.minute - 570); ok = (di >= 0) & (mi >= 0) & (mi < 390)
    v = np.array([[b[f] for f in F] + [b["vw"]] for b in rows], np.float32); x[di[ok], :, mi[ok]] = v[ok]; return x


def stamp(day, minute):
    return (pd.Timestamp(day, tz="America/New_York") + pd.Timedelta(minutes=minute)).isoformat()


def pull(sym, days, asof):
    """All 1-minute raw bars of one ticker from the first to the last session of `days` (one request chain; pre/post-market bars come
    along and are dropped by grid)."""
    lib.guard(days[0], days[-1]); lib.guard_dates(days); k = dict(asof=asof) if asof else {}
    return grid(lib.pages("bars", [sym], stamp(days[0], 570), stamp(days[-1], 959), timeframe="1Min", adjustment="raw", **k).get(sym, []), days)


def save(f, **k):
    np.savez_compressed(f + ".tmp.npz", **k); os.replace(f + ".tmp.npz", f)


def ev_job(a):
    f, sym, asof, days, half, meta = a
    if os.path.exists(f): return 0
    x = pull(sym, days, asof); save(f, days=np.array(days), half=np.array(half, bool), x=x, sym=sym, **meta); return int(np.isfinite(x[:, 3]).any(1).sum())


def chunks(S, cal, n=10):
    """Needed sessions -> request groups: each group spans at most n calendar sessions on one side of the locked block."""
    out = []
    for d in sorted(S):
        if out and cal.ix[d] - cal.ix[out[-1][0]] < n and cal.b[cal.ix[d]] == cal.b[cal.ix[out[-1][0]]]: out[-1].append(d)
        else: out.append([d])
    return out


def idx_job(days):
    days = [d for d in days if not os.path.exists(f"{D}/idx/{d}.npz")]
    if not days: return 0
    lib.guard(days[0], days[-1]); lib.guard_dates(days)
    x = grid(lib.pages("bars", ["SPY"], stamp(days[0], 570), stamp(days[-1], 959), timeframe="1Min", adjustment="raw").get("SPY", []), days)
    for i, d in enumerate(days): save(f"{D}/idx/{d}.npz", days=np.array([d]), sym=np.array(["SPY"]), x=x[i:i + 1])
    return len(days)


def _batch(a):
    fn, b = a
    with ThreadPoolExecutor(lib.workers(4)) as ex: return sum(ex.map(fn, b)), lib.N[0]


def run(fn, J, tag):
    """16 streams: 4 processes x 4 threads (1 x 1 in slow mode)."""
    B = [J[i:i + 16] for i in range(0, len(J), 16)]; t0 = time.time(); n = 0
    with ProcessPoolExecutor(lib.workers(4)) as ex:
        for i, (k, r) in enumerate(ex.map(_batch, [(fn, b) for b in B])):
            n += k; print(tag, i + 1, len(B), n, round(time.time() - t0), flush=True) if (i + 1) % 20 == 0 else None
    print(tag, "done", n, "seconds", round(time.time() - t0), "requests logged so far", lib.nreq(), flush=True)


def events(quiet=False):
    """Kept events with their window sessions; everything that cannot be used is counted, never silently lost."""
    e = pd.read_parquet(D + "/events.parquet"); cal = lib.Cal(); P = print if not quiet else (lambda *a, **k: None)
    P("events on file:", len(e), "| dropped by s1 list:", e["drop"].ne("").sum()); P(e["drop"][e["drop"].ne("")].value_counts().to_string())
    e = e[e["drop"].eq("")].copy(); W = [cal.window(l, LO, HI) for l in e.lock_day]; bad = [w is None or cal.window(l, NEED_LO, HI) is None for w, l in zip(W, e.lock_day)]
    P("re-check: windows -32..+8 crossing the locked block / past the last session:", sum(bad)); e["W"] = W; e = e[[not b for b in bad]]
    for w in e.W: lib.guard(w[0], w[-1])
    if os.path.exists(D + "/inputs.parquet"):
        i = pd.read_parquet(D + "/inputs.parquet"); i = i[(i.kind == "main") & i.pull]; n = len(e)
        e = e.merge(i[["sym", "seg", "lock_day"]], on=["sym", "seg", "lock_day"]); P("eligible at D-11 and not dropped (s3_match.py inputs):", len(e), "of", n)
    else: P("inputs.parquet not there yet: every kept event would be pulled (run s3_match.py inputs first to pull only eligible ones)")
    P("kept:", len(e), e.cls.value_counts().to_dict()); return e


def extras():
    return pd.read_parquet(D + "/extra.parquet") if os.path.exists(D + "/extra.parquet") else pd.DataFrame(columns=["sym", "seg", "asof", "d0", "d1"])


def need_sessions(e, ex):
    cal = lib.Cal(); s = set(d for w in e.W for d in w) | set(d for a, b in zip(ex.d0, ex.d1) for d in cal.d[cal.ix[a]:cal.ix[b] + 1])
    lib.guard_dates(s); return sorted(s)


def daily_jobs():
    x = pd.read_parquet(D + "/ipo_list.parquet"); x = x[x.cls.isin(DAILY_CLS)]; J = []
    for m0, g in x.groupby("m0"):
        a = m0 + "-01"; b = str((pd.Timestamp(a) + pd.Timedelta(days=431)).date()); asof = min(str((pd.Timestamp(a) + pd.offsets.MonthEnd(0)).date()), lib.LAST); P = list(zip(g.sym, g.seg))
        J += [((m0, p, q, i), (P[i:i + 30], p, q, asof)) for p, q in lib.split_range(a, b) for i in range(0, len(P), 30)]
    return x, J + [(("SPY", p, q), ([("SPY", -1)], p, q, None)) for p, q in lib.W]


def daily_job(a):
    """Raw + split-adjusted daily bars of up to 30 runs (one listing month, so a ticker appears once): rows carry the RUN (seg)."""
    P, p, q, asof = a; k = dict(asof=asof) if asof else {}; seg = dict(P); z = {}
    for adj in ("split", "raw"):
        z[adj] = {(s, b["t"][:10]): b for s, v in lib.pages("bars", list(seg), p, q, timeframe="1Day", adjustment=adj, **k).items() for b in lib.live(v)}
    return [(s, seg[s], d, z["split"][s, d]["o"], z["split"][s, d]["h"], z["split"][s, d]["l"], z["split"][s, d]["c"], z["split"][s, d]["v"], r["o"], r["h"], r["l"], r["c"], r["v"], r["n"], r["vw"])
            for (s, d), r in z["raw"].items() if (s, d) in z["split"]]


def trim(d, x_all):
    """Keep each run's own rows: from its first day up to (not including) the first day of the next run of the same ticker, at most
    NDAY + 1 sessions; one row per (ticker, run, day)."""
    f = x_all.sort_values(["sym", "seg"])[["sym", "seg", "first_day"]].copy(); f["next_first"] = f.groupby("sym").first_day.shift(-1).fillna("9999-12-31")
    c = d.merge(f, on=["sym", "seg"]); c = c[(c.day >= c.first_day) & (c.day < c.next_first)].sort_values(["sym", "seg", "day"]).drop_duplicates(["sym", "seg", "day"])
    return c[c.groupby(["sym", "seg"]).cumcount() <= NDAY].drop(columns=["first_day", "next_first"])


def daily():
    lib.assert_closed(); x, J = daily_jobs(); print(len(x), "candidate runs", len(J), "jobs x 2 adjustments =", 2 * len(J), "requests (+ paging for SPY)", flush=True)
    d = lib.run_parts("daily", J, daily_job, DCOL); lib.guard_dates(d.day); assert (d.rv > 0).all()
    spy = d[d.seg == -1].sort_values("day").drop_duplicates("day"); c = trim(d[d.seg >= 0], pd.read_parquet(D + "/ipo_list.parquet"))
    out = pd.concat([c, spy], ignore_index=True); out.to_parquet(D + "/daily.parquet"); e = pd.read_parquet(D + "/events.parquet"); e = e[e["drop"].eq("")]
    n = c.groupby(["sym", "seg"]).size(); miss = e[[k not in n.index for k in zip(e.sym, e.seg)]]
    print(len(out), "rows;", len(n), "runs with bars;", "kept events with NO daily bars (counted, not scored):", len(miss), list(miss.sym[:20]), "| requests logged", lib.nreq())


def minute_jobs(e):
    cal = lib.Cal()
    return [(f"{D}/m1/{r.sym}_{r.seg}_{r.lock_day}.npz", r.sym, r.first_day, r.W, [d in cal.half for d in r.W], dict(first_day=r.first_day, lock_day=r.lock_day, cls=r.cls, seg=r.seg)) for r in e.itertuples()]


def minute():
    lib.assert_closed(); os.makedirs(D + "/m1", exist_ok=True); J = minute_jobs(events()); J = [j for j in J if not os.path.exists(j[0])]
    print(len(J), "event windows to pull, 1-4 requests each (34 sessions; up to 32,640 bars with pre/post-market = 4 pages for a liquid name)", flush=True); run(ev_job, J, "minute")


def extra_jobs():
    x = extras(); cal = lib.Cal(); J = []; bad = 0
    for r in x.itertuples():
        if r.d0 not in cal.ix or r.d1 not in cal.ix or cal.b[cal.ix[r.d0]] != cal.b[cal.ix[r.d1]] or r.d1 > lib.LAST: bad += 1; continue
        days = list(cal.d[cal.ix[r.d0]:cal.ix[r.d1] + 1]); J.append((f"{D}/m1x/{r.sym}_{r.seg}_{r.d0}_{r.d1}.npz", r.sym, r.asof, days, [d in cal.half for d in days], dict(seg=r.seg)))
    return J, bad


def extra():
    lib.assert_closed(); os.makedirs(D + "/m1x", exist_ok=True); J, bad = extra_jobs()
    print(len(J), "extra windows (matched controls, placebo days),", bad, "refused (cross the locked block / past the last session)", flush=True); run(ev_job, [j for j in J if not os.path.exists(j[0])], "extra")


def index():
    lib.assert_closed(); os.makedirs(D + "/idx", exist_ok=True); cal = lib.Cal()
    S = [d for d in need_sessions(events(), extras()) if not os.path.exists(f"{D}/idx/{d}.npz")]; C = chunks(S, cal)
    print(len(S), "sessions in", len(C), "requests (10 sessions each, + paging)", flush=True); run(idx_job, C, "index")


# ---------------------------------------------------------------- half-spread sample (PREREG section 5)
DVG = [(10e6, 30e6, "10-30M"), (30e6, 100e6, "30-100M"), (100e6, np.inf, "100M+")]


def quote_sample():
    """360 symbol-days, seed 23: 60 per DV20 group x period, drawn from sessions D0..D3 (half days out) of the eligible `ipo` events.
    Drawn from the inputs file alone, before any minute bar is read."""
    i = pd.read_parquet(D + "/inputs.parquet"); i = i[(i.kind == "main") & i.pull & (i.cls == "ipo")]; cal = lib.Cal(); R = []
    for r in i.itertuples():
        for d in cal.window(r.d0, 0, 3) or []:
            if d not in cal.half: R.append((r.sym, r.seg, r.first_day, d, r.period, next(n for a, b, n in DVG if a <= r.dv20 < b), r.px11))
    R = pd.DataFrame(R, columns=["sym", "seg", "first_day", "day", "period", "dvg", "px11"]).sort_values(["period", "dvg", "sym", "day"]); g = np.random.default_rng(23)
    return pd.concat([c.iloc[np.sort(g.choice(len(c), min(60, len(c)), replace=False))] for _, c in R.groupby(["period", "dvg"], sort=True)], ignore_index=True)


def quote_job(a):
    """First 10 seconds of SIP quotes at 09:50 and 15:55 ET. Only the MEDIAN half-spread in bp and the quote count are kept: no price."""
    sym, seg, first_day, day = a; out = []
    for which, m in (("in", 590), ("out", 955)):
        t0 = pd.Timestamp(day, tz="America/New_York") + pd.Timedelta(minutes=m)
        q = lib.pages("quotes", [sym], t0.isoformat(), (t0 + pd.Timedelta(seconds=10)).isoformat(), cap=1, asof=first_day).get(sym, [])
        h = [1e4 * (x["ap"] - x["bp"]) / (x["ap"] + x["bp"]) for x in q if x.get("bp", 0) > 0 and x.get("ap", 0) >= x["bp"]]
        out.append((sym, seg, day, which, float(np.median(h)) if h else np.nan, len(h)))
    return out


def quotes():
    lib.assert_closed(); S = quote_sample(); print(len(S), "symbol-days x 2 times =", 2 * len(S), "requests;", S.groupby(["period", "dvg"]).size().to_dict(), flush=True)
    q = lib.run_parts("quotes", [((r.sym, r.seg, r.day), (r.sym, r.seg, r.first_day, r.day)) for r in S.itertuples()], quote_job, QCOL)
    q = q.merge(S, on=["sym", "seg", "day"]); lib.guard_dates(q.day); q.to_parquet(D + "/quotes.parquet")
    print(len(q), "rows; symbol-day-times without any quote:", int(q.hs.isna().sum()), "| requests logged", lib.nreq())


def est():
    if not os.path.exists(D + "/events.parquet"):
        print("events.parquet not built yet. Rough plan for ~3,000 kept events of which ~1,500 pass the D-11 eligibility rule, ~5,000 daily candidates:")
        print("  daily   ~ 2 x (125 month groups x 2 windows + 5,000 / 30) = ~850 requests\n  minute  ~ 1,500 eligible x 1-4 pages (34 sessions, up to 32,640 bars with pre/post-market) = 2,500-6,000 requests"
              "\n  extra   ~ 1,500 x up to 3 control windows (13 sessions, merged when they overlap) + 2 x 1,500 placebo windows (15 sessions) = ~6,000-9,000 requests"
              "\n  index   ~ 2,550 sessions / 10 per request = ~260 requests (+ paging)\n  quotes  = 720 requests\n  total   ~ 10,000-17,000 requests"); return
    e = events(); x, J = daily_jobs(); ex, _ = extra_jobs(); S = need_sessions(e, extras()); C = chunks(S, lib.Cal())
    print(f"daily: {len(x)} candidate runs, {2 * len(J)} requests\nminute: {len(e)} windows x 34 sessions, {len(e)}-{4 * len(e)} requests (1-4 pages each)"
          f"\nextra: {len(ex)} windows, {len(ex)}-{2 * len(ex)} requests\nindex: {len(S)} sessions = {len(C)} requests (+ paging)\nquotes: 720 requests"
          f"\ntotal about {2 * len(J) + 2 * len(e) + int(1.3 * len(ex)) + len(C) + 720} requests (worst case {2 * len(J) + 4 * len(e) + 2 * len(ex) + 2 * len(C) + 720})"
          f"\nalready on disk: {len(glob.glob(D + '/m1/*.npz'))} event windows, {len(glob.glob(D + '/m1x/*.npz'))} extra windows, {len(glob.glob(D + '/idx/*.npz'))} index sessions")


def selftest():
    days = ["2021-03-12", "2021-03-15"]                                      # daylight saving started 2021-03-14: 09:30 ET = 14:30Z then 13:30Z
    mk = lambda t, c, v=100: dict(t=t, o=c, h=c, l=c, c=c, v=v, n=3, vw=c)
    x = grid([mk("2021-03-12T14:30:00Z", 1), mk("2021-03-12T20:59:00Z", 2), mk("2021-03-12T13:00:00Z", 9), mk("2021-03-15T13:30:00Z", 3), mk("2021-03-15T19:59:00Z", 4), mk("2021-03-15T20:00:00Z", 9),
              mk("2021-03-16T13:30:00Z", 9), mk("2021-03-15T15:00:00Z", 7, 0)], days)
    assert x[0, 3, 0] == 1 and x[0, 3, 389] == 2 and x[1, 3, 0] == 3 and x[1, 3, 389] == 4 and np.isfinite(x[:, 3]).sum() == 4 and x[0, 4, 0] == 100 and x[0, 6, 0] == 1
    for bad in (["2024-10-30", "2024-11-01"], ["2025-02-27", "2025-03-03"]):
        try: pull("SPY", bad, None); raise SystemExit("guard failed")
        except RuntimeError: pass
    cal = lib.Cal(); assert cal.window("2024-10-25", LO, HI) is None and cal.window("2025-03-10", LO, HI) is None and len(cal.window("2021-06-08", LO, HI)) == 34
    assert cal.window("2025-04-07", LO, HI) is not None and cal.window("2025-04-07", NEED_LO, HI) is None          # D-25 clear of the block, D-32 not: dropped now
    assert lib.lockup_day("2019-05-10", cal)[0] == "2019-11-06" and lib.lockup_day("2024-06-03", cal)[0] is None and lib.lockup_day("2020-12-10", cal)[0] == "2021-06-08"
    assert lib.lockup_day("2018-11-21", cal)[0] == "2019-05-20", lib.lockup_day("2018-11-21", cal)       # +180 days = Monday 2019-05-20
    assert lib.lockup_day("2021-01-05", cal)[0] == "2021-07-06"                                           # +180 days = Sunday 2021-07-04 -> holiday Monday -> Tuesday
    c = chunks(["2024-10-25", "2024-10-28", "2024-10-31", "2025-03-03", "2025-03-04", "2025-03-20"], cal); assert [len(q) for q in c] == [3, 2, 1], c
    assert stamp("2021-03-15", 570) == "2021-03-15T09:30:00-04:00" and "2021-11-26" in cal.half
    f = pd.DataFrame(dict(sym=["PS", "PS"], seg=[0, 1], first_day=["2018-05-17", "2026-03-02"])); d = pd.DataFrame(dict(sym="PS", seg=[0, 0, 1, 1, 0], day=["2018-05-17", "2026-03-03", "2026-03-02", "2018-06-01", "2018-05-17"]))
    t = trim(d, f); assert sorted(zip(t.seg, t.day)) == [(0, "2018-05-17"), (1, "2026-03-02")], t            # both owners of a reused ticker keep their own rows
    print("selftest ok (grid, placeholder bars, daylight saving, locked-block guard, -32 window, lock-up day rule, index batching, run-keyed daily); market hours now:", lib.market_hours())


if __name__ == "__main__":
    {"est": est, "daily": daily, "minute": minute, "index": index, "extra": extra, "quotes": quotes, "selftest": selftest}[sys.argv[1]]()
