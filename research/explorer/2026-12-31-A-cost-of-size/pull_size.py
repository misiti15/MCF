"""A21 cost of size: SIP facts around the sampled Live fills (PREREG + AMENDMENTS 7). GET only, feed=sip, writes no R, scores nothing.
ONE process (file lock), ONE request at a time, hard sleep between request starts (default 1.35 s = 44.4 / minute).
Resumable: one JSON line per event appended to the output file; events already there are skipped; request totals kept in a state file.

usage: python3 pull_size.py [--sample sample.csv] [--out _scratch/ev.jsonl] [--gap 1.35] [--max-events N] [--max-requests 7000]
                            [--only-order 3,17,...] [--retry-errors]

Per event (2 requests; a few need 1-2 extra trade pages, capped at 150 in total):
  entry: trades [t0, t0 + 300 s] with t0 = signal_time + 0.25 s, then the NBBO (with sizes) prevailing at t0.
  stop : trades [max(entry_time, exit_time - 90 s), exit_time + 303 s]; trigger = first eligible round-lot print at / through the
         journal stop up to exit_time + 2 s; case a / b / c sets t0 (AMENDMENTS 7); then the NBBO prevailing at t0.
Keys are read from the environment and never printed. Educational only - not financial advice."""
import os, sys, json, time, fcntl, argparse
import pandas as pd, requests

HERE = os.path.dirname(os.path.abspath(__file__))
B = "https://data.alpaca.markets/v2/stocks"
# prints that do not set the last sale / cannot elect a stop (CTA + UTP), as in A5's pull_events.py; odd lots (I) are KEPT and flagged
BADC = set("4 7 9 B C G H L M N P Q R T U V W Z".split()) | {"6", "5"}
HALF = {"2026-12-24"}                       # close 13:00 ET
NY = "America/New_York"
RETRY_WAIT, RETRIES, MAX_EXTRA_EVENT, MAX_EXTRA_TOTAL, MAX_SKIPS_ROW = 60, 3, 2, 150, 3

ap = argparse.ArgumentParser()
ap.add_argument("--sample", default=HERE + "/sample.csv"); ap.add_argument("--out", default=HERE + "/_scratch/ev.jsonl")
ap.add_argument("--gap", type=float, default=1.35); ap.add_argument("--max-events", type=int, default=10 ** 9)
ap.add_argument("--max-requests", type=int, default=7000); ap.add_argument("--only-order", default="")
ap.add_argument("--retry-errors", action="store_true")
A = ap.parse_args()
assert A.gap >= 1.334, "limiter: at most 45 requests / minute"
STATE_F = A.out + ".state.json"


class Stop(Exception): pass
class Skip(Exception): pass


STATE = {"requests": 0, "extra_pages": 0}
SES = requests.Session()
SES.headers.update({"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]})
_last = [0.0]


def save_state():
    with open(STATE_F + ".tmp", "w") as h: json.dump(STATE, h)
    os.replace(STATE_F + ".tmp", STATE_F)


def get(path, **p):
    """one throttled GET; 429 / 5xx / network error: wait 60 s, up to 3 retries, then Skip. Every attempt counts as a request."""
    p["feed"] = "sip"
    for k in range(RETRIES + 1):
        if STATE["requests"] >= A.max_requests: raise Stop(f"request cap {A.max_requests} reached")
        w = _last[0] + A.gap - time.monotonic()
        if w > 0: time.sleep(w)
        _last[0] = time.monotonic(); STATE["requests"] += 1; save_state()
        try:
            r = SES.get(f"{B}/{path}", params=p, timeout=30); code = r.status_code
        except requests.RequestException as e:
            code = -1; why = type(e).__name__
        if code == 200: return r.json()
        if code in (401, 403): raise Stop(f"HTTP {code}: not authorised, stopping")
        if code in (-1, 429, 500, 502, 503, 504):
            print(f"  HTTP {code if code > 0 else why} on {path.split('/')[-1]}, waiting {RETRY_WAIT} s (try {k + 1})", flush=True)
            time.sleep(RETRY_WAIT); _last[0] = time.monotonic(); continue
        raise Skip(f"HTTP {code}")
    raise Skip("retries used up")


def ts(x):
    t = pd.Timestamp(x); return t.tz_localize("UTC") if t.tzinfo is None else t.tz_convert("UTC")
iso = lambda t: t.strftime("%Y-%m-%dT%H:%M:%S.%f") + "Z"
ok = lambda q: q["bp"] > 0 and q["ap"] > 0 and q["ap"] >= q["bp"]
D025 = pd.Timedelta("250ms")


def close_of(t0):
    """the regular close (UTC) of t0's own ET date"""
    d = t0.tz_convert(NY); return d.normalize().replace(hour=13 if d.strftime("%Y-%m-%d") in HALF else 16).tz_convert("UTC")


def window(t0):
    d = t0.tz_convert(NY); op = d.normalize().replace(hour=9, minute=30).tz_convert("UTC")
    return 0.0 if t0 < op else round(max(0.0, min(300.0, (close_of(t0) - t0).total_seconds())), 3)


def page(sym, a, b, tok=None):
    p = dict(start=iso(a), end=iso(b), sort="asc", limit=10000)
    if tok: p["page_token"] = tok
    j = get(f"{sym}/trades", **p); return j.get("trades") or [], j.get("next_page_token")


def one(r):
    sym, sd, leg, q = r["symbol"], int(r["side"]), r["leg"], int(r["shares"])
    o = dict(order=int(r["order"]), acct=r["acct"], id=int(r["id"]), leg=leg, symbol=sym, date=r["date"])
    req0 = STATE["requests"]; extra = 0
    if leg == "entry":
        t0 = ts(r["signal_time"]) + D025; a, b, trig_end = t0, t0 + pd.Timedelta("300s"), None
    else:
        te, tx = ts(r["entry_time"]), ts(r["exit_time"])
        a, b, trig_end = max(te, tx - pd.Timedelta("90s")), tx + pd.Timedelta("303s"), tx + pd.Timedelta("2s")
        t0 = None
    raw, tok = page(sym, a, b); pages = 1
    need = max(25 * q, 10 * int(r["agg_shares"]))        # 25x at 10% of every print; also 10x of the same-minute total

    def facts():
        """eligible prints with their time; for stops also the trigger and t0"""
        nonlocal t0
        good = [(ts(p["t"]), p) for p in raw if not (set(p.get("c") or []) & BADC)]
        if leg == "stop" and (not tok or (raw and ts(raw[-1]["t"]) > trig_end)):
            stop = float(r["stop"])
            hit = lambda p: p["p"] <= stop + 1e-9 if sd > 0 else p["p"] >= stop - 1e-9
            f = next(((t, p) for t, p in good if t <= trig_end and hit(p) and "I" not in (p.get("c") or [])), None)
            beats = sd * (float(r["exit"]) - stop) / float(r["risk_ps"])      # paper exit better than the stop, in R
            if int(r["stop_tight"]) or f is None: case = "c"
            elif f[0] <= tx: case = "a"
            else: case = "c" if beats > 0.02 else "b"
            o.update(case=case, exit_beats_stop_r=round(beats, 4), win_s=round((tx - a).total_seconds(), 3),
                     trig=None if f is None else dict(t=f[1]["t"], px=f[1]["p"], lead_s=round((tx - f[0]).total_seconds(), 6),
                                                      from_start_s=round((f[0] - a).total_seconds(), 6)))
            t0 = (f[0] if case in "ab" else tx) + D025
        return good

    while True:
        good = facts()
        if not tok: break
        if t0 is not None:                               # is the first page enough?
            W = window(t0); end = t0 + pd.Timedelta(seconds=W)
            if raw and ts(raw[-1]["t"]) >= end: break
            inw = [p for t, p in good if t0 < t <= end]
            if sum(.1 * p["s"] for p in inw) >= need and sum(.1 * p["s"] for p in inw if "I" not in (p.get("c") or [])) >= 10 * q: break
        if extra >= MAX_EXTRA_EVENT or STATE["extra_pages"] >= MAX_EXTRA_TOTAL: break
        more, tok = page(sym, a, b, tok); raw += more; pages += 1; extra += 1; STATE["extra_pages"] += 1
    if t0 is None:                                       # stop leg whose trigger window was never covered: no clock
        o.update(cut=True, err="trigger window not covered", pages=pages, nreq=STATE["requests"] - req0); return o
    W = window(t0); end = t0 + pd.Timedelta(seconds=W)
    last = ts(raw[-1]["t"]) if raw else None
    covered = (not tok) or (last is not None and last >= t0 + pd.Timedelta("300s"))
    inw = [p for t, p in good if t0 < t <= end]
    done25 = sum(.1 * p["s"] for p in inw) >= need and sum(.1 * p["s"] for p in inw if "I" not in (p.get("c") or [])) >= 10 * q
    o.update(t0=iso(t0), W=W, pages=pages, trunc=bool(tok), covered_s=300.0 if covered else round((last - t0).total_seconds(), 3),
             cut=bool(not covered and not done25 and (last is None or last < end)),
             n_raw=len(raw), n_dropped=sum(1 for p in raw if ts(p["t"]) > t0 and (set(p.get("c") or []) & BADC)),
             pr=[[round((t - t0).total_seconds(), 6), p["p"], p["s"], int("I" in (p.get("c") or [])), p.get("x", "")]
                 for t, p in good if t0 < t <= t0 + pd.Timedelta("300s")])
    qs = get(f"{sym}/quotes", start=iso(t0 - pd.Timedelta("600s")), end=iso(t0), sort="desc", limit=10).get("quotes") or []
    c = next((x for x in qs if ok(x) and ts(x["t"]) <= t0), None)
    o["q"] = None if c is None else dict(t=c["t"], bp=c["bp"], bs=c["bs"], ap=c["ap"], **{"as": c["as"]},
                                         age=round((t0 - ts(c["t"])).total_seconds(), 6), bx=c.get("bx", ""), ax=c.get("ax", ""))
    o["usable"] = c is not None
    o["nreq"] = STATE["requests"] - req0
    return o


if __name__ == "__main__":
    os.makedirs(os.path.dirname(A.out), exist_ok=True)
    lock = open(A.out + ".lock", "w")
    try: fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError: sys.exit("another pull_size.py is running on this output: one process only")
    if os.path.exists(STATE_F): STATE.update(json.load(open(STATE_F)))
    S = pd.read_csv(A.sample, dtype={"symbol": str}, keep_default_na=False).sort_values("order")
    done, errs = set(), set()
    if os.path.exists(A.out):
        for ln in open(A.out):
            try: e = json.loads(ln)
            except ValueError: continue                  # a half-written last line: the event is pulled again
            (errs if "err" in e and "t0" not in e else done).add(e["order"])
    if not A.retry_errors: done |= errs
    todo = S[~S.order.isin(done)]
    if A.only_order: todo = todo[todo.order.isin([int(x) for x in A.only_order.split(",")])]
    todo = todo.head(A.max_events).to_dict("records")
    print(f"sample {len(S)} events, already in file {len(done)}, to pull now {len(todo)}; requests so far {STATE['requests']} "
          f"(cap {A.max_requests}), gap {A.gap} s, about {len(todo) * 2 * max(A.gap, 1.35) / 60:.0f} minutes", flush=True)
    t_start, n, row, nerr, why = time.time(), 0, 0, 0, "finished"
    with open(A.out, "a") as h:
        for r in todo:
            try:
                e = one(r); row = 0
            except Skip as x:
                e = dict(order=int(r["order"]), acct=r["acct"], id=int(r["id"]), leg=r["leg"], symbol=r["symbol"], date=r["date"],
                         err=f"skipped: {x}"); row += 1
            except Stop as x:
                why = str(x); break
            nerr += "err" in e
            h.write(json.dumps(e, separators=(",", ":")) + "\n"); h.flush(); n += 1
            if n % 100 == 0:
                el = time.time() - t_start
                print(f"{n}/{len(todo)} events, {STATE['requests']} requests in all, {STATE['extra_pages']} extra pages, {nerr} errors, "
                      f"{el / 60:.1f} min, about {(len(todo) - n) * el / n / 60:.0f} min left", flush=True)
            if row >= MAX_SKIPS_ROW:
                why = f"{MAX_SKIPS_ROW} skipped events in a row"; break
    save_state()
    print(f"STOP: {why}. events written this run {n} (errors {nerr}); in file now {len(done) + n} of {len(S)}; "
          f"requests in all {STATE['requests']}, extra pages {STATE['extra_pages']}, {(time.time() - t_start) / 60:.1f} min", flush=True)
