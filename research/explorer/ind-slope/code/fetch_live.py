"""I9 / T3 Live: the bars behind the slope / trend reading at entry, for every Live-traded symbol-day (journal run kind "paper", Graveyard included as its own account). Alpaca market
data, GET only (v2/stocks/bars); the keys come from the environment and are never printed or written. No order endpoint is touched. This script reads symbols, dates and trade COUNTS
from the journals, never R, P/L or prices.

usage: fetch_live.py plan JOURNALS OUT       counts only: symbol-days and an upper bound of the requests. No API call; safe at any hour.
       fetch_live.py run  JOURNALS OUT       the pull. REFUSES between 09:25 and 16:05 ET on a weekday (the full pull runs after 16:05 ET), unless SAMPLE=1.
env  END=YYYY-MM-DD   last COMPLETE Live session (default 2026-12-30); later trades are ignored
     RPM              requests a minute, one thread (default 150; never above 190). SAMPLE=1 caps it at 20.
     SAMPLE=1         dry-run slice, allowed inside market hours: at most 60 symbol-days (the SAMPLE_DAYS last sessions <= END, default 3, x the 20 most-traded symbols of each day,
                      picked on trade counts only), at most 20 requests a minute and a HARD cap of 30 requests in total. Use a separate OUT folder for it.
     ALPACA_API_KEY / ALPACA_SECRET_KEY
writes OUT/m1/<date>.parquet     1-min raw SIP bars 09:30..16:00 ET of that session for its traded symbols          (symbol, t, o, h, l, c, v; t = bar start, America/New_York)
       OUT/p5/<date>.parquet     5-min raw SIP bars of the TWO sessions before <date> for the same symbols (09:30..16:00): the warm-up the live LabStrategy frame carries
                                 (`tail5` = the last 60 prior 5-min bars, mcf/data/priors.py), so emaDiff / SMA20 at entry are the values the rule saw
       OUT/daily_raw.parquet, OUT/daily_split.parquet    daily SIP bars 2026-08-24..END, raw and split-adjusted, for the prior-14-day ATR and the split check (as I1's t3_live_daily.py)
       OUT/FETCH.log             one line per file: requests, rows
Resumable: a file that exists is skipped (write to .tmp, then rename); delete OUT/m1/<last date>.parquet if it was fetched from a mid-session journal copy.
Locked block: nothing before 2026-08-24 is requested. Educational only - not financial advice."""
import glob, math, os, sqlite3, sys, time
from pathlib import Path
import pandas as pd
NY = "America/New_York"; A, D0 = "2026-10-06", "2026-08-24"; assert D0 > "2025-02-28", "locked block"
URL = "https://data.alpaca.markets/v2/stocks/bars"; CH1, CH5, CHD = 60, 60, 100          # symbols per call: 1-min (<= 3 pages), prior 5-min (<= 3 pages: the API also returns extended-hours bars, dropped after the call), daily (1 page)


def traded(J, end):
    """symbol, date, n closed paper trades (counts only)"""
    P = []
    for f in sorted(glob.glob(str(Path(J) / "*.db")) + glob.glob(str(Path(J) / "graveyard" / "*.db"))):
        c = sqlite3.connect(f"file:{f}?mode=ro", uri=True); P.append(pd.read_sql("select t.symbol, substr(t.date, 1, 10) as date, count(*) as n from trades t join runs r on r.id = t.run_id where r.kind = 'paper' and t.exit_time is not null group by 1, 2", c)); c.close()
    t = pd.concat(P).groupby(["symbol", "date"], as_index=False).n.sum(); return t[t.date.between(A, end)].reset_index(drop=True)
def prior_start(d, sessions):
    """first day of the prior-bars window: the second session before d (from the journals' own session list); before the list starts, 6 calendar days back"""
    i = sessions.index(d); return sessions[i - 2] if i >= 2 else str((pd.Timestamp(d) - pd.Timedelta(days=6)).date())
def plan(sd, sessions):
    n = sd.groupby("date").symbol.nunique(); m1 = int(sum(math.ceil(k / CH1) * 3 for k in n)); p5 = int(sum(math.ceil(k / CH5) * 3 for k in n)); dl = 2 * math.ceil(sd.symbol.nunique() / CHD)
    return dict(sessions=len(n), symbol_days=int(n.sum()), symbols=int(sd.symbol.nunique()), req_m1_upper=m1, req_p5=p5, req_daily=dl, req_total_upper=m1 + p5 + dl)


class Api:
    def __init__(self, rpm, cap, sample=False):
        import requests
        self.s = requests.Session(); self.h = {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}; self.gap = 60.0 / rpm; self.cap = cap; self.n = 0; self.last = 0.0; self.sample = sample
    def get(self, p):
        import requests
        for a in range(6):
            assert self.n < self.cap, f"hard request cap {self.cap} reached: stopped"
            assert self.sample or not inside_hours(), "market hours (09:25-16:05 ET) began during the pull: stopped; run again after 16:05 ET (resumable)"
            w = self.last + self.gap - time.time()
            if w > 0: time.sleep(w)
            self.last = time.time(); self.n += 1
            try:
                r = self.s.get(URL, params=p, headers=self.h, timeout=60)
                if r.status_code == 200: return r.json()
                print("http", r.status_code, r.text[:80].replace("\n", " "), flush=True)
                if r.status_code in (401, 403): raise SystemExit("not authorised: stopped")
            except requests.RequestException as e: print("err", type(e).__name__, flush=True)
            time.sleep(min(60, 5 * (a + 1)))
        raise RuntimeError("gave up after 6 tries")
    def bars(self, syms, tf, start, end, adj, chunk):
        out = []
        for i in range(0, len(syms), chunk):
            tok = None
            while True:
                p = dict(symbols=",".join(syms[i:i + chunk]), timeframe=tf, start=start, end=end, limit=10000, adjustment=adj, feed="sip")
                if tok: p["page_token"] = tok
                j = self.get(p)
                for s, b in (j.get("bars") or {}).items():
                    x = pd.DataFrame(b)[["t", "o", "h", "l", "c", "v"]]; x.insert(0, "symbol", s); out.append(x)
                tok = j.get("next_page_token")
                if not tok: break
        x = pd.concat(out, ignore_index=True) if out else pd.DataFrame(columns=["symbol", "t", "o", "h", "l", "c", "v"]); x["t"] = pd.to_datetime(x.t, utc=True).dt.tz_convert(NY); return x
def inside_hours():
    now = pd.Timestamp.now(tz=NY); return bool(now.dayofweek < 5 and 9 * 60 + 25 <= now.hour * 60 + now.minute <= 16 * 60 + 5)
def utc(d, hm): return pd.Timestamp(f"{d} {hm}", tz=NY).tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ")
def save(x, f, log, n0, api):
    t = f.with_suffix(".tmp"); x.to_parquet(t, index=False); t.rename(f); line = f"{f.parent.name}/{f.name} requests {api.n - n0} rows {len(x)} symbols {x.symbol.nunique()}"; print(line, flush=True); log.write(line + "\n"); log.flush()


def main():
    mode, J, OUT = sys.argv[1], sys.argv[2], Path(sys.argv[3]); end = os.environ.get("END", "2026-12-30"); sample = os.environ.get("SAMPLE") == "1"
    t = traded(J, end); sessions = sorted(t.date.unique()); print(f"Live closed trades to END={end}: {int(t.n.sum())} trades, {len(t)} symbol-days, {t.symbol.nunique()} symbols, {len(sessions)} sessions {sessions[0]}..{sessions[-1]} (counts only; no R read)")
    if sample:
        days = sessions[-int(os.environ.get("SAMPLE_DAYS", "3")):]; t = pd.concat([g.sort_values(["n", "symbol"], ascending=[False, True]).head(20) for d, g in t[t.date.isin(days)].groupby("date")]); assert len(t) <= 60
        print(f"SAMPLE=1: {len(t)} symbol-days on {days} (the 20 most-traded symbols of each day, by trade count)")
    pl = plan(t, sessions); print("PLAN:", pl, "| at RPM", 20 if sample else min(float(os.environ.get("RPM", "150")), 190.0), "about", round(pl["req_total_upper"] / (20 if sample else min(float(os.environ.get("RPM", "150")), 190.0)), 1), "min at most")
    if mode == "plan": print("plan only: no request made. CONFIGS scored by this command: 0"); return
    inside = inside_hours()
    assert sample or not inside, "market hours (09:25-16:05 ET): the full pull runs after 16:05 ET. SAMPLE=1 is the only mode allowed now."
    rpm = min(float(os.environ.get("RPM", "150")), 190.0); cap = 10 ** 9
    if sample: rpm, cap = min(rpm, 20.0), 30; assert pl["req_total_upper"] <= cap, pl
    api = Api(rpm, cap, sample); (OUT / "m1").mkdir(parents=True, exist_ok=True); (OUT / "p5").mkdir(exist_ok=True); log = open(OUT / "FETCH.log", "a"); t0 = time.time()
    for adj in ("raw", "split"):
        f = OUT / f"daily_{adj}.parquet"
        if f.exists(): continue
        n0 = api.n; x = api.bars(sorted(t.symbol.unique()), "1Day", D0, end, adj, CHD); x["date"] = x.t.dt.strftime("%Y-%m-%d"); save(x.drop(columns="t"), f, log, n0, api)
    for d in sorted(t.date.unique()):
        syms = sorted(t[t.date == d].symbol.unique())
        f = OUT / "m1" / f"{d}.parquet"
        if not f.exists(): n0 = api.n; save(api.bars(syms, "1Min", utc(d, "09:30"), utc(d, "15:59"), "raw", CH1), f, log, n0, api)
        f = OUT / "p5" / f"{d}.parquet"
        if not f.exists():
            n0 = api.n; x = api.bars(syms, "5Min", utc(prior_start(d, sessions), "09:30"), utc(d, "00:00"), "raw", CH5); m = x.t.dt.hour * 60 + x.t.dt.minute; save(x[(m >= 570) & (m < 960)], f, log, n0, api)
    print(f"DONE: {api.n} requests in {round(time.time() - t0)} s ({rpm:g} a minute at most) -> {OUT} | CONFIGS scored by this command: 0")


if __name__ == "__main__":
    if len(sys.argv) < 4 or sys.argv[1] not in ("plan", "run"): sys.exit(__doc__)
    main()
