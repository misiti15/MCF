"""A5 cost audit: compact SIP facts around every Live fill (GET only; run outside 09:25-16:05 ET). Writes no R, scores nothing.
usage: pull_events.py live.pkl outdir [date ...]
Per lot: NBBO at the paper entry (submit and fill clocks), at the exit fill, and, for stop exits, at the first SIP print
at/through the stop; for targets, the best print beyond the limit from the paper fill to the end of that minute."""
import os, sys, json, time, threading
from datetime import datetime, timezone, timedelta
from concurrent.futures import ThreadPoolExecutor
from zoneinfo import ZoneInfo
import pandas as pd, requests
ET = ZoneInfo("America/New_York")
now = datetime.now(ET); hm = now.hour * 100 + now.minute
assert now.weekday() > 4 or not (925 <= hm < 1605), "market hours: no bulk pulls"
B = "https://data.alpaca.markets/v2/stocks"
H = {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}
loc = threading.local(); LAT = [0, .1, .25, .5, 1, 2]
# prints that do not set the last sale / cannot elect a stop (CTA+UTP): odd lot I is KEPT but flagged
BADC = set("4 7 9 B C G H L M N P Q R T U V W Z".split()) | {"6", "5"}

def get(path, **p):
    s = getattr(loc, "s", None)
    if s is None: s = loc.s = requests.Session(); s.headers.update(H)
    p["feed"] = "sip"
    for k in range(7):
        try: r = s.get(f"{B}/{path}", params=p, timeout=30)
        except requests.RequestException: time.sleep(1 + k); continue
        if r.status_code == 200: return r.json()
        if r.status_code in (429, 500, 502, 503, 504): time.sleep(1.5 * (k + 1)); continue
        raise RuntimeError(f"{r.status_code} {path}")
    raise RuntimeError("retries " + path)

def ts(x):
    t = pd.Timestamp(x); return t.tz_localize("UTC") if t.tzinfo is None else t.tz_convert("UTC")
iso = lambda t: t.isoformat().replace("+00:00", "Z")
ok = lambda q: q["bp"] > 0 and q["ap"] > 0 and q["ap"] >= q["bp"]

def nbbo(sym, t):
    """NBBO prevailing at t + each latency: [age_s, bid, ask, bidsize, asksize] or None. trunc = page ended before +2 s."""
    a = get(f"{sym}/quotes", start=iso(t - pd.Timedelta("10min")), end=iso(t), sort="desc", limit=20).get("quotes") or []
    b = get(f"{sym}/quotes", start=iso(t), end=iso(t + pd.Timedelta("2s")), sort="asc", limit=10000)
    pre = next((q for q in a if ok(q)), None); post = [q for q in (b.get("quotes") or []) if ok(q)]
    pt = [(ts(q["t"]) - t).total_seconds() for q in post]; out = {}
    for L in LAT:
        c, age = pre, None
        for q, d in zip(post, pt):
            if d <= L: c = q
            else: break
        if c: out[str(L)] = [round(L - (ts(c["t"]) - t).total_seconds(), 3), c["bp"], c["ap"], c["bs"], c["as"]]
    return dict(q=out, trunc=bool(b.get("next_page_token")))

def prints(sym, a, b, cap=6):
    out, tok = [], None
    for _ in range(cap):
        p = dict(start=iso(a), end=iso(b), sort="asc", limit=10000)
        if tok: p["page_token"] = tok
        j = get(f"{sym}/trades", **p); out += j.get("trades") or []; tok = j.get("next_page_token")
        if not tok: break
    return out, bool(tok)

def one(r):
    o = dict(acct=r["acct"], id=int(r["id"]))
    try:
        sym, sd, why = r["symbol"], int(r["side"]), r["exit_reason"]
        te, tx, tsig = ts(r["entry_time"]), ts(r["exit_time"]), ts(r["signal_time"])
        o["ent_sub"] = nbbo(sym, tsig); o["ent_fill"] = nbbo(sym, te); o["ex_fill"] = nbbo(sym, tx)
        if why == "stop":
            a = max(te, tx - pd.Timedelta("90s")); pr, cut = prints(sym, a, tx + pd.Timedelta("2s"))
            hit = lambda p: p["p"] <= r["stop"] + 1e-9 if sd > 0 else p["p"] >= r["stop"] - 1e-9
            good = [p for p in pr if not (set(p.get("c") or []) & BADC)]
            f = next((p for p in good if hit(p)), None)
            fr = next((p for p in good if hit(p) and "I" not in (p.get("c") or [])), None)
            o["n_prints"] = len(good); o["cut"] = cut
            o["win_s"] = (tx - a).total_seconds()
            for k, p in (("trig", f), ("trig_round", fr)):
                if p:
                    t = ts(p["t"]); o[k] = dict(px=p["p"], lead_s=(tx - t).total_seconds(), from_start_s=(t - a).total_seconds())
                    if k == "trig" or t != ts(f["t"]): o[k].update(nbbo(sym, t))
        elif why == "target":
            end = min(tx.floor("min") + pd.Timedelta("1min"), tx + pd.Timedelta("60s"))
            pr, cut = prints(sym, tx - pd.Timedelta("1s"), end)
            g = [p["p"] for p in pr if not (set(p.get("c") or []) & BADC)]
            o["best_print"] = (max(g) if sd > 0 else min(g)) if g else None; o["cut"] = cut
    except Exception as e: o["err"] = f"{type(e).__name__}: {str(e)[:120]}"
    return o

if __name__ == "__main__":
    t = pd.read_pickle(sys.argv[1]); out = sys.argv[2]
    for d in sys.argv[3:] or sorted(t.date.unique()):
        f = f"{out}/{d}.jsonl"
        if os.path.exists(f): continue
        g = t[t.date == d].to_dict("records"); t0 = time.time()
        with ThreadPoolExecutor(48) as ex: res = list(ex.map(one, g))
        with open(f + ".tmp", "w") as h: h.writelines(json.dumps(x) + "\n" for x in res)
        os.replace(f + ".tmp", f)
        print(d, len(g), "err", sum("err" in x for x in res), f"{time.time()-t0:.0f}s", flush=True)
