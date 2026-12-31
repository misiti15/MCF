# Educational only — not financial advice
"""Educational only — not financial advice

KH-09 data builder, OPTION pull (PREREG.md sections 2, 4, 8).  Research only.  GET only.  Prints COUNTS only.

Endpoints (both GET, keys from the environment, never printed or written):
  https://paper-api.alpaca.markets/v2/options/contracts   strike / expiry grid (open_interest, close_price and
                                                           their dates are DROPPED at parse: last values = look-ahead)
  https://data.alpaca.markets/v1beta1/options/bars         OPRA 1-minute trade bars (only minutes with a trade)

Guards
  - every date parameter is asserted >= 2025-04-07 (so the locked block 2024-11-01..2025-02-28 cannot be asked)
  - one shared pacer: <= 50 requests a minute between 09:25 and 16:05 ET on a weekday, <= 110 otherwise; back-off
    on HTTP 429 / 5xx; every request counted in <out>/opt/requests.json; hard cap 12,000
  - bulk stages refuse to run between 09:25 and 16:05 ET unless --smoke (at most 3 sessions)
  - raw answers are not kept: only parsed rows

Stages (resume-safe)
  probe      weekly-capable candidates: names with >= 1 listed standard call on the probe expiry
  contracts  per calendar week: the candidates' standard contracts with an expiry in that week, strikes around the
             week's 09:50 prices
  bars       per session: the chosen call and put of every candidate in E950(s) (+ SPY, QQQ), bars starting
             09:40..10:29 ET; on a same-day-expiry pick also the next expiry (for tomorrow's stale control)
  exits      per scored session: names with a spread-table row and an entry print, bars 11:20..11:29, 15:45..15:59
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd
import requests

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
ET = "America/New_York"
PAPER = "https://paper-api.alpaca.markets/v2/options/contracts"
OBARS = "https://data.alpaca.markets/v1beta1/options/bars"
OTRADES = "https://data.alpaca.markets/v1beta1/options/trades"
ALLOWED = (PAPER, OBARS, OTRADES)
FIRST_OPT = "2025-04-07"
LAST_SESSION = "2026-12-23"
LOCK = ("2024-11-01", "2025-02-28")
HARD_CAP = 12000
PROBES = ["2025-04-11", "2025-04-25", "2025-07-11", "2025-09-26", "2025-12-12", "2026-02-27", "2026-05-08",
          "2026-07-31", "2026-10-09", "2026-12-11"]
ANCHORS = ["SPY", "QQQ"]
SPREAD_TABLE = os.path.join(ROOT, "research", "options_1206", "out", "spread_table.csv")
LIQ = os.path.join(ROOT, "research", "options_1206", "out", "liquidity_by_name.csv")
M_A, M_B = 10, 59                    # bars starting 09:40 .. 10:29
EXIT_WINS = ((110, 119), (375, 389))  # 11:20..11:29, 15:45..15:59
ENTRY = (21, 29)                     # 09:51..09:59


def log(msg: str) -> None:
    print(f"[{dt.datetime.now(dt.timezone.utc).astimezone(__import__('zoneinfo').ZoneInfo(ET)):%H:%M:%S} ET] {msg}",
          flush=True)


def et_now() -> dt.datetime:
    import zoneinfo
    return dt.datetime.now(zoneinfo.ZoneInfo(ET))


def market_hours() -> bool:
    n = et_now()
    return n.weekday() < 5 and dt.time(9, 25) <= n.time() < dt.time(16, 5)


# ----------------------------------------------------------------------------------------------------------
# pacer + GET
# ----------------------------------------------------------------------------------------------------------
class Api:
    def __init__(self, out: str):
        self.path = os.path.join(out, "opt", "requests.json")
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        self.lk = threading.Lock()
        self.next_t = 0.0
        self.c = json.load(open(self.path)) if os.path.exists(self.path) else {
            "total": 0, "contracts": 0, "bars": 0, "trades": 0, "http429": 0, "http5xx": 0, "errors": 0,
            "first_et": None, "last_et": None, "max_per_minute": 0, "by_minute": {}}
        self.s = requests.Session()
        self.h = {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"],
                  "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}

    def save(self) -> None:
        with self.lk:
            json.dump(self.c, open(self.path + ".tmp", "w"))
            os.replace(self.path + ".tmp", self.path)

    def _slot(self, kind: str) -> None:
        with self.lk:
            assert self.c["total"] < HARD_CAP, "hard cap of 12,000 Alpaca requests reached"
            rate = 50.0 if market_hours() else 105.0
            now = time.time()
            t = max(now, self.next_t)
            self.next_t = t + 60.0 / rate
            self.c["total"] += 1
            self.c[kind] += 1
            n = et_now()
            key = f"{n:%Y-%m-%d %H:%M}"
            self.c["by_minute"][key] = self.c["by_minute"].get(key, 0) + 1
            self.c["max_per_minute"] = max(self.c["max_per_minute"], self.c["by_minute"][key])
            self.c["first_et"] = self.c["first_et"] or f"{n:%Y-%m-%d %H:%M:%S}"
            self.c["last_et"] = f"{n:%Y-%m-%d %H:%M:%S}"
            if self.c["total"] % 50 == 0:
                json.dump(self.c, open(self.path + ".tmp", "w"))
                os.replace(self.path + ".tmp", self.path)
        if t > now:
            time.sleep(t - now)

    def get(self, url: str, params: dict) -> dict:
        assert url in ALLOWED, "endpoint not on the GET allow-list"
        for k in ("start", "end", "expiration_date", "expiration_date_gte", "expiration_date_lte"):
            if k in params:
                d = str(params[k])[:10]
                assert d >= FIRST_OPT and not (LOCK[0] <= d <= LOCK[1]), f"date parameter {k}={d} refused"
                with self.lk:
                    self.c["min_date_param"] = min(self.c.get("min_date_param") or d, d)
        kind = "contracts" if url == PAPER else "bars" if url == OBARS else "trades"
        for att in range(12):
            self._slot(kind)
            try:
                r = self.s.get(url, headers=self.h, params=params, timeout=90)
            except requests.RequestException:
                with self.lk:
                    self.c["errors"] += 1
                time.sleep(min(30, 2 + 3 * att))
                continue
            if r.status_code == 429 or r.status_code >= 500:
                with self.lk:
                    self.c["http429" if r.status_code == 429 else "http5xx"] += 1
                    self.next_t = max(self.next_t, time.time() + min(60, 5 + 5 * att))    # everyone backs off
                time.sleep(min(60, 5 + 5 * att))
                continue
            if r.status_code != 200:
                raise RuntimeError(f"HTTP {r.status_code} from {url.split('/')[-1]}: {r.text[:200]}")
            return r.json()
        raise RuntimeError("GET failed after 12 attempts")


def utc_iso(day: str, m: int) -> str:
    """Minute m after 09:30 ET on `day` as a UTC stamp (handles EDT / EST)."""
    t = pd.Timestamp(f"{day} 09:30", tz=ET) + pd.Timedelta(minutes=int(m))
    return t.tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ")


# ----------------------------------------------------------------------------------------------------------
# inputs from the stock side
# ----------------------------------------------------------------------------------------------------------
def load_base(out: str) -> pd.DataFrame:
    b = pd.read_parquet(os.path.join(out, "base09.parquet"), columns=["session", "symbol", "c950", "split", "rank"])
    b = b[(b.session >= FIRST_OPT) & (b.session <= LAST_SESSION)].copy()
    b["symbol"] = b.symbol.astype(str)
    return b


def anchor_rows(out: str, sessions: list[str]) -> pd.DataFrame:
    rows = []
    for s in sessions:
        d = pd.read_parquet(os.path.join(out, "daily", f"{s}.parquet"), columns=["symbol", "c950"])
        d = d[d.symbol.isin(ANCHORS)]
        rows.append(d.assign(session=s))
    return pd.concat(rows, ignore_index=True)


def names_frame(out: str) -> pd.DataFrame:
    """(session, symbol, c950) for every E950 row of the pull range plus the two anchors (once each)."""
    b = load_base(out)
    a = anchor_rows(out, sorted(b.session.unique()))
    x = pd.concat([b[["session", "symbol", "c950"]], a[["session", "symbol", "c950"]]], ignore_index=True)
    return x.drop_duplicates(["session", "symbol"]).sort_values(["session", "symbol"]).reset_index(drop=True)


def probe_of(session: str) -> str:
    lim = str(dt.date.fromisoformat(session) + dt.timedelta(days=4))
    ok = [p for p in PROBES if p <= lim]
    assert ok, f"no probe expiry for {session}"
    return ok[-1]


def monday_of(day: str) -> str:
    d = dt.date.fromisoformat(day)
    return str(d - dt.timedelta(days=d.weekday()))


def std_rows(j: dict) -> tuple[list[tuple], int]:
    """Standard contracts only (root = underlying, size 100, multiplier 100, an OCC symbol that starts with the
    root).  open_interest / close_price and their dates are never read."""
    rows, bad = [], 0
    for c in j.get("option_contracts") or []:
        u = c.get("underlying_symbol")
        std = (c.get("root_symbol") == u and str(c.get("size")) == "100" and str(c.get("multiplier", "100")) == "100"
               and str(c.get("symbol", "")).startswith(u) and len(c["symbol"]) == len(u) + 15)
        if not std:
            bad += 1
            continue
        rows.append((u, c["symbol"], c["type"], c["expiration_date"], float(c["strike_price"]), c.get("style", ""),
                     c.get("status", "")))
    return rows, bad


CCOLS = ["underlying", "osym", "type", "expiry", "strike", "style", "status"]


def contracts_call(api: Api, params: dict) -> tuple[list[tuple], int, int]:
    rows, bad, pages, tok = [], 0, 0, None
    while True:
        p = dict(params, limit=10000)
        if tok:
            p["page_token"] = tok
        try:
            j = api.get(PAPER, p)
        except RuntimeError as e:                     # one unknown underlying fails the whole call: drop it, retry
            msg = str(e)
            if "invalid underlying symbols" not in msg:
                raise
            badn = set(msg.split("invalid underlying symbols:")[1].strip(' "}').replace(" ", "").split(","))
            keep = [x for x in params["underlying_symbols"].split(",") if x not in badn]
            assert len(keep) < len(params["underlying_symbols"].split(",")), msg
            if not keep:
                return rows, bad, pages
            params = dict(params, underlying_symbols=",".join(keep))
            tok = None
            continue
        r, b = std_rows(j)
        rows += r
        bad += b
        pages += 1
        tok = j.get("next_page_token")
        if not tok:
            return rows, bad, pages


# ----------------------------------------------------------------------------------------------------------
# probe: weekly-capable candidates
# ----------------------------------------------------------------------------------------------------------
def stage_probe(api: Api, out: str, sessions: list[str] | None, workers: int) -> None:
    nf = names_frame(out)
    if sessions:
        nf = nf[nf.session.isin(sessions)]
    nf = nf.assign(probe=nf.session.map({s: probe_of(s) for s in nf.session.unique()}))
    os.makedirs(os.path.join(out, "opt", "probe"), exist_ok=True)
    jobs = []
    for p, g in nf.groupby("probe"):
        path = os.path.join(out, "opt", "probe", f"{p}.json")
        done = json.load(open(path)) if os.path.exists(path) else {}
        todo = sorted(set(g.symbol) - set(done))
        for i in range(0, len(todo), 60):
            jobs.append((p, todo[i:i + 60]))
    log(f"probe: {len(jobs)} batches")
    lk = threading.Lock()

    def run(job):
        p, names = job
        res = {n: 0 for n in names}
        for status in (["inactive"] if p < str(et_now().date()) else ["inactive", "active"]):
            rows, _bad, _pg = contracts_call(api, {"underlying_symbols": ",".join(names), "status": status,
                                                   "expiration_date": p, "type": "call"})
            for r in rows:
                res[r[0]] = res.get(r[0], 0) + 1
        with lk:
            path = os.path.join(out, "opt", "probe", f"{p}.json")
            done = json.load(open(path)) if os.path.exists(path) else {}
            done.update(res)
            json.dump(done, open(path + ".tmp", "w"))
            os.replace(path + ".tmp", path)
    with ThreadPoolExecutor(workers) as ex:
        list(ex.map(run, jobs))
    api.save()
    for p in sorted(nf.probe.unique()):
        d = json.load(open(os.path.join(out, "opt", "probe", f"{p}.json")))
        log(f"probe {p}: names asked {len(d)}, with >= 1 standard call {sum(v > 0 for v in d.values())}")


def cand_frame(out: str, nf: pd.DataFrame) -> pd.DataFrame:
    """nf rows that are weekly-capable candidates on their session (probe rule)."""
    pr = {}
    for p in PROBES:
        path = os.path.join(out, "opt", "probe", f"{p}.json")
        if os.path.exists(path):
            pr[p] = json.load(open(path))
    nf = nf.assign(probe=nf.session.map({s: probe_of(s) for s in nf.session.unique()}))
    n = np.array([pr.get(p, {}).get(s, -1) for p, s in zip(nf.probe, nf.symbol)])
    assert (n >= 0).all(), "a name-session has no probe answer: run the probe stage first"
    return nf[n > 0].reset_index(drop=True)


# ----------------------------------------------------------------------------------------------------------
# contracts per calendar week
# ----------------------------------------------------------------------------------------------------------
def stage_contracts(api: Api, out: str, sessions: list[str] | None, workers: int) -> None:
    nf = names_frame(out)
    if sessions:
        nf = nf[nf.session.isin(sessions)]
    cf = cand_frame(out, nf)
    cf["week"] = cf.session.map(monday_of)
    os.makedirs(os.path.join(out, "opt", "contracts"), exist_ok=True)
    today = str(et_now().date())
    jobs = []
    for w, g in cf.groupby("week"):
        mpath = os.path.join(out, "opt", "contracts", f"{w}.names.json")
        done = json.load(open(mpath)) if os.path.exists(mpath) else {}
        a = g.groupby("symbol").c950.agg(["min", "max"]).reset_index()
        a = a[~a.symbol.isin(done) & np.isfinite(a["min"])].sort_values(["min", "symbol"])
        batch = []
        for r in a.itertuples(index=False):
            if batch and (len(batch) >= 120 or max(r.max, max(x.max for x in batch)) / batch[0].min > 1.5):
                jobs.append((w, batch))
                batch = []
            batch.append(r)
        if batch:
            jobs.append((w, batch))
    log(f"contracts: {len(jobs)} batches over {cf.week.nunique()} weeks")
    lk = threading.Lock()

    def run(job):
        w, batch = job
        lo = 0.80 * min(x.min for x in batch)
        hi = 1.25 * max(x.max for x in batch)
        sun = str(dt.date.fromisoformat(w) + dt.timedelta(days=6))
        rows, bad, pages = [], 0, 0
        for status in (["inactive"] if sun < today else ["inactive", "active"]):
            r, b, pg = contracts_call(api, {"underlying_symbols": ",".join(x.symbol for x in batch), "status": status,
                                            "expiration_date_gte": w, "expiration_date_lte": sun,
                                            "strike_price_gte": f"{lo:.2f}", "strike_price_lte": f"{hi:.2f}"})
            rows += r
            bad += b
            pages += pg
        df = pd.DataFrame(rows, columns=CCOLS).drop_duplicates("osym")
        with lk:
            path = os.path.join(out, "opt", "contracts", f"{w}.parquet")
            if os.path.exists(path):
                df = pd.concat([pd.read_parquet(path), df], ignore_index=True).drop_duplicates("osym")
            df.to_parquet(path + ".tmp", index=False)
            os.replace(path + ".tmp", path)
            mpath = os.path.join(out, "opt", "contracts", f"{w}.names.json")
            done = json.load(open(mpath)) if os.path.exists(mpath) else {}
            for x in batch:
                done[x.symbol] = {"k_lo": round(lo, 2), "k_hi": round(hi, 2), "nonstandard_in_batch": bad}
            json.dump(done, open(mpath + ".tmp", "w"))
            os.replace(mpath + ".tmp", mpath)
    with ThreadPoolExecutor(workers) as ex:
        list(ex.map(run, jobs))
    api.save()
    n = sum(len(pd.read_parquet(os.path.join(out, "opt", "contracts", f), columns=["osym"]))
            for f in os.listdir(os.path.join(out, "opt", "contracts")) if f.endswith(".parquet"))
    log(f"contracts: {n} standard contract rows on disk")


# ----------------------------------------------------------------------------------------------------------
# contract choice (shared with the assemble stage)
# ----------------------------------------------------------------------------------------------------------
def load_contracts(out: str, weeks: list[str]) -> pd.DataFrame:
    fr = []
    for w in weeks:
        p = os.path.join(out, "opt", "contracts", f"{w}.parquet")
        if os.path.exists(p):
            fr.append(pd.read_parquet(p))
    if not fr:
        return pd.DataFrame(columns=CCOLS)
    return pd.concat(fr, ignore_index=True).drop_duplicates("osym")


def pick_for_session(session: str, names: pd.DataFrame, con: pd.DataFrame) -> pd.DataFrame:
    """names: symbol, c950 (last close at or before the 09:49 bar).  con: contracts of this and next week.
    main = nearest listed expiry E with session <= E <= session + 8 calendar days, strike nearest the price with
    both a call and a put (tie: lower).  next = when E == session, the same on the nearest expiry AFTER the
    session (<= session + 8 days): tomorrow's stale control needs an expiry >= tomorrow."""
    lim = str(dt.date.fromisoformat(session) + dt.timedelta(days=8))
    con = con[(con.expiry >= session) & (con.expiry <= lim)]
    rows = []
    by = {u: g for u, g in con.groupby("underlying")}
    for r in names.itertuples(index=False):
        g = by.get(r.symbol)
        if g is None or not np.isfinite(r.c950):
            rows.append((r.symbol, "main", "", np.nan, "", "", 0, 0, False))
            continue
        exps = sorted(g.expiry.unique())
        todo = [("main", exps[0])]
        if exps[0] == session and len(exps) > 1:
            todo.append(("next", exps[1]))
        for which, e in todo:
            ge = g[g.expiry == e]
            c = ge[ge.type == "call"].set_index("strike").osym
            p = ge[ge.type == "put"].set_index("strike").osym
            ks = np.array(sorted(set(c.index) & set(p.index)))
            if not len(ks):
                rows.append((r.symbol, which, e, np.nan, "", "", len(exps), 0, False))
                continue
            k = ks[np.argmin(np.abs(ks - r.c950))]                    # sorted ascending: argmin takes the lower on a tie
            edge = bool((k == ks[0] or k == ks[-1]) and len(ks) > 1 and abs(k - r.c950) / r.c950 > 0.05)
            rows.append((r.symbol, which, e, float(k), c[k], p[k], len(exps), len(ks), edge))
    return pd.DataFrame(rows, columns=["symbol", "which", "expiry", "strike", "call_sym", "put_sym", "n_exp",
                                       "n_strikes", "edge_strike"]).assign(session=session)


def parse_bars(j: dict, day: str, lo: int, hi: int) -> list[tuple]:
    rows = []
    base = pd.Timestamp(f"{day} 09:30", tz=ET).tz_convert("UTC")
    for sym, bl in (j.get("bars") or {}).items():
        for b in bl:
            t = pd.Timestamp(b["t"])
            m = (t - base).total_seconds() / 60.0
            assert m == int(m), f"bar stamp not on a minute: {b['t']}"
            if lo <= m <= hi:
                rows.append((sym, int(m), float(b["c"]), float(b.get("vw", np.nan)), int(b["v"]), int(b.get("n", 0))))
    return rows


BCOLS = ["osym", "m", "c", "vw", "v", "n"]


def bars_call(api: Api, day: str, syms: list[str], lo: int, hi: int, chunk: int = 400) -> tuple[pd.DataFrame, int]:
    rows, nreq = [], 0
    for i in range(0, len(syms), chunk):
        tok = None
        while True:
            p = {"symbols": ",".join(syms[i:i + chunk]), "timeframe": "1Min", "start": utc_iso(day, lo),
                 "end": utc_iso(day, hi), "limit": 10000}
            if tok:
                p["page_token"] = tok
            j = api.get(OBARS, p)
            nreq += 1
            rows += parse_bars(j, day, lo, hi)
            tok = j.get("next_page_token")
            if not tok:
                break
    return pd.DataFrame(rows, columns=BCOLS), nreq


def stage_bars(api: Api, out: str, sessions: list[str] | None, workers: int) -> None:
    nf = names_frame(out)
    if sessions:
        nf = nf[nf.session.isin(sessions)]
    cf = cand_frame(out, nf)
    for sub in ("bars", "pick"):
        os.makedirs(os.path.join(out, "opt", sub), exist_ok=True)
    todo = [s for s in sorted(cf.session.unique()) if not os.path.exists(os.path.join(out, "opt", "bars", f"{s}.parquet"))]
    log(f"bars: {len(todo)} sessions to pull")

    def run(s):
        assert FIRST_OPT <= s <= LAST_SESSION
        w = monday_of(s)
        con = load_contracts(out, [w, str(dt.date.fromisoformat(w) + dt.timedelta(days=7))])
        pk = pick_for_session(s, cf[cf.session == s][["symbol", "c950"]], con)
        syms = sorted(set(pk.call_sym[pk.call_sym != ""]) | set(pk.put_sym[pk.put_sym != ""]))
        b, nreq = bars_call(api, s, syms, M_A, M_B)
        pk.to_parquet(os.path.join(out, "opt", "pick", f"{s}.parquet"), index=False)
        b.to_parquet(os.path.join(out, "opt", "bars", f"{s}.parquet.tmp"), index=False)
        os.replace(os.path.join(out, "opt", "bars", f"{s}.parquet.tmp"), os.path.join(out, "opt", "bars", f"{s}.parquet"))
        log(f"bars {s}: candidates {pk.symbol.nunique()}, contracts asked {len(syms)}, with a bar {b.osym.nunique()}, "
            f"requests {nreq}")
    with ThreadPoolExecutor(workers) as ex:
        list(ex.map(run, todo))
    api.save()


# ----------------------------------------------------------------------------------------------------------
# exits (trade legs): names with a spread-table row (W, delta 0.5) and an entry print on both legs
# ----------------------------------------------------------------------------------------------------------
def tradable_names() -> set:
    t = pd.read_csv(SPREAD_TABLE, dtype={"db": str})
    return set(t[(t.eb == "W") & (t.db.astype(float) == 0.5)].under.astype(str))


def entry_legs(pk: pd.DataFrame, b: pd.DataFrame) -> pd.DataFrame:
    """Per main pick: each leg's first bar starting 09:51..09:59 (minute and vw).  entry_ok = both legs have one
    and the two minutes are at most 3 apart."""
    e = b[(b.m >= ENTRY[0]) & (b.m <= ENTRY[1])].sort_values(["osym", "m"]).drop_duplicates("osym")
    e = e.set_index("osym")
    x = pk[(pk.which == "main") & (pk.call_sym != "")].copy()
    for leg in ("call", "put"):
        x[f"m_e_{leg}"] = x[f"{leg}_sym"].map(e.m).fillna(-1).astype(int)
        x[f"e_{leg}"] = x[f"{leg}_sym"].map(e.vw)
    x["entry_ok"] = (x.m_e_call >= 0) & (x.m_e_put >= 0) & ((x.m_e_call - x.m_e_put).abs() <= 3)
    return x


def stage_exits(api: Api, out: str, sessions: list[str] | None, workers: int) -> None:
    st = pd.read_csv(os.path.join(out, "sessions.csv"))
    scored = set(st[st.scored & ((st.block == "holdout") | (st.dev_part == "score"))].session)
    trad = tradable_names()
    os.makedirs(os.path.join(out, "opt", "exits"), exist_ok=True)
    have = sorted(f[:-8] for f in os.listdir(os.path.join(out, "opt", "bars")) if f.endswith(".parquet"))
    todo = [s for s in have if s in scored and (not sessions or s in sessions)
            and not os.path.exists(os.path.join(out, "opt", "exits", f"{s}.parquet"))]
    log(f"exits: {len(todo)} sessions to pull")

    def run(s):
        pk = pd.read_parquet(os.path.join(out, "opt", "pick", f"{s}.parquet"))
        b = pd.read_parquet(os.path.join(out, "opt", "bars", f"{s}.parquet"))
        x = entry_legs(pk[pk.symbol.isin(trad)], b)
        x = x[x.entry_ok]
        syms = sorted(set(x.call_sym) | set(x.put_sym))
        fr, nreq = [], 0
        for lo, hi in EXIT_WINS:
            d, n = bars_call(api, s, syms, lo, hi)
            fr.append(d)
            nreq += n
        d = pd.concat(fr, ignore_index=True) if fr else pd.DataFrame(columns=BCOLS)
        d.to_parquet(os.path.join(out, "opt", "exits", f"{s}.parquet.tmp"), index=False)
        os.replace(os.path.join(out, "opt", "exits", f"{s}.parquet.tmp"), os.path.join(out, "opt", "exits", f"{s}.parquet"))
        log(f"exits {s}: names with a spread row and an entry print {len(x)}, contracts with an exit-window bar "
            f"{d.osym.nunique()}, requests {nreq}")
    with ThreadPoolExecutor(workers) as ex:
        list(ex.map(run, todo))
    api.save()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["probe", "contracts", "bars", "exits", "all"])
    ap.add_argument("--out", required=True)
    ap.add_argument("--smoke", default="", help="comma list of at most 3 sessions (allowed during market hours)")
    ap.add_argument("--workers", type=int, default=6)
    a = ap.parse_args()
    sessions = [s for s in a.smoke.split(",") if s] or None
    if sessions:
        assert len(sessions) <= 3, "a smoke test is at most 3 sessions"
    else:
        assert not market_hours(), "bulk option pull refused between 09:25 and 16:05 ET (use --smoke)"
    api = Api(a.out)
    try:
        for stg in (["probe", "contracts", "bars", "exits"] if a.stage == "all" else [a.stage]):
            {"probe": stage_probe, "contracts": stage_contracts, "bars": stage_bars, "exits": stage_exits}[stg](
                api, a.out, sessions, a.workers)
    finally:
        api.save()
        log("requests so far (this builder, cumulative): " + json.dumps({k: v for k, v in api.c.items() if k != "by_minute"}))


if __name__ == "__main__":
    main()
