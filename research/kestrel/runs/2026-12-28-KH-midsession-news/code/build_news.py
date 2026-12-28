#!/usr/bin/env python3
"""KH-02 news builder (PREREG.md section 2).  Educational only - not financial advice.

Research only.  GET https://data.alpaca.markets/v1beta1/news (include_content=false, limit=50, paginated),
keys from env ALPACA_API_KEY / ALPACA_SECRET_KEY (never printed, never written).  Writes ONLY to --out (scratch).

Stages
  pull    by symbol chunk (200 names) x calendar month, all hours, 2026-04-29..2026-12-24 (UTC window to
          2026-12-25T05:00Z).  One unit = (symbol set, chunk, month) -> <out>/news_raw/<set>_<chunk>_<YYYY-MM>.jsonl
          + .done marker (resume-safe: finished units are skipped).  Global rate limiter shared by the worker
          threads: <= --rpm requests / minute; the ET clock is checked before EVERY request and the limit drops
          to 45 / minute between 09:25 and 16:05 ET.  429 -> exponential backoff.
          Symbol sets: `u` = the 1,021 kind STOCK lab names (PREREG universe);  `x` = extra names given with
          --extra FILE (catalogue-universe names outside U, used only for the capture base rate).
  split   raw units -> <out>/news/<ET date>.parquet (one row per item x symbol tag; id, created_at, updated_at,
          symbol, n_symbols, headline, url, source) and <out>/news_all.parquet.
  check   re-pull reproducibility against the stored log research/steady_1201/newslog/data (ids and stamps).

Usage
  build_news.py pull  --out DIR [--rpm 130] [--threads 6] [--extra FILE]
  build_news.py split --out DIR
  build_news.py check --out DIR
"""
from __future__ import annotations

import argparse
import datetime as dt
import glob
import json
import os
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from zoneinfo import ZoneInfo

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
URL = "https://data.alpaca.markets/v1beta1/news"
ET = ZoneInfo("America/New_York")
START = "2026-04-29T00:00:00Z"
END = "2026-12-25T05:00:00Z"            # 2026-12-25 00:00 ET
CHUNK = 200
MONTHS = ["2026-04", "2026-05", "2026-06", "2026-07", "2026-08", "2026-09", "2026-10", "2026-11", "2026-12"]


def log(msg: str) -> None:
    print(f"[{dt.datetime.now(ET):%H:%M:%S} ET] {msg}", flush=True)


def universe() -> list[str]:
    """The 1,021 kind STOCK names: research/lab_symbols.txt x explorer tradable-shorts classes.csv."""
    lab = {ln.strip() for ln in open(os.path.join(ROOT, "research", "lab_symbols.txt")) if ln.strip()}
    c = pd.read_csv(os.path.join(ROOT, "research", "explorer", "2026-12-26-B-tradable-shorts", "results",
                                 "classes.csv"))
    u = sorted(c.loc[c.symbol.isin(lab) & (c.kind == "STOCK"), "symbol"].astype(str))
    assert len(u) == 1021, len(u)
    return u


def month_window(ym: str) -> tuple[str, str]:
    y, m = int(ym[:4]), int(ym[5:])
    lo = f"{ym}-01T00:00:00Z"
    hi = f"{y + (m == 12)}-{(m % 12) + 1:02d}-01T00:00:00Z"
    return max(lo, START), min(hi, END)


class Limiter:
    """Token spacing shared by all threads; market-hours aware (ET clock read before every request)."""

    def __init__(self, rpm: float):
        self.rpm = rpm
        self.lock = threading.Lock()
        self.next = 0.0
        self.n = 0
        self.n429 = 0

    def wait(self) -> None:
        with self.lock:
            now = dt.datetime.now(ET)
            hm = now.hour * 60 + now.minute
            in_mkt = now.weekday() < 5 and (9 * 60 + 25) <= hm < (16 * 60 + 5)
            rpm = min(self.rpm, 45.0) if in_mkt else self.rpm
            gap = 60.0 / rpm
            t = time.monotonic()
            slot = max(t, self.next)
            self.next = slot + gap
            self.n += 1
        if slot > t:
            time.sleep(slot - t)


def pull_unit(sess, lim: Limiter, out: str, tag: str, k: int, syms: list[str], ym: str) -> int:
    base = os.path.join(out, "news_raw", f"{tag}_{k:03d}_{ym}")
    if os.path.exists(base + ".done"):
        return 0
    lo, hi = month_window(ym)
    if lo >= hi:
        open(base + ".done", "w").close()
        return 0
    # `end` is inclusive in this API: stop one second before the next unit's start
    hi_incl = (pd.Timestamp(hi) - pd.Timedelta(seconds=1)).strftime("%Y-%m-%dT%H:%M:%SZ")
    p = {"symbols": ",".join(syms), "start": lo, "end": hi_incl, "limit": 50, "sort": "asc",
         "include_content": "false"}
    rows = []
    while True:
        for attempt in range(10):
            lim.wait()
            try:
                r = sess.get(URL, params=p, timeout=60)
            except Exception:
                time.sleep(5 * (attempt + 1))
                continue
            if r.status_code == 429:
                lim.n429 += 1
                time.sleep(min(120, 10 * 2 ** attempt))
                continue
            if r.status_code >= 500:
                time.sleep(5 * (attempt + 1))
                continue
            r.raise_for_status()
            break
        else:
            raise RuntimeError(f"unit {tag}_{k}_{ym}: failed after retries")
        j = r.json()
        for n in j.get("news", []):
            rows.append({"id": n["id"], "created_at": n["created_at"], "updated_at": n.get("updated_at"),
                         "symbols": n.get("symbols") or [], "headline": n.get("headline") or "",
                         "url": n.get("url") or "", "source": n.get("source") or ""})
        tok = j.get("next_page_token")
        if not tok:
            break
        p["page_token"] = tok
    with open(base + ".jsonl.tmp", "w") as fh:
        for x in rows:
            fh.write(json.dumps(x) + "\n")
    os.replace(base + ".jsonl.tmp", base + ".jsonl")
    open(base + ".done", "w").close()
    log(f"unit {tag}_{k:03d}_{ym}: {len(rows)} items ({lim.n} requests so far, {lim.n429} x 429)")
    return len(rows)


def stage_pull(a) -> None:
    import requests
    os.makedirs(os.path.join(a.out, "news_raw"), exist_ok=True)
    sets = [("u", universe())]
    if a.extra:
        ex = sorted({ln.strip() for ln in open(a.extra) if ln.strip()} - set(sets[0][1]))
        sets.append(("x", ex))
        json.dump(ex, open(os.path.join(a.out, "news_raw", "x_symbols.json"), "w"))
    units = []
    for tag, syms in sets:
        for k in range(0, len(syms), CHUNK):
            for ym in MONTHS:
                units.append((tag, k // CHUNK, syms[k:k + CHUNK], ym))
    sess = requests.Session()
    sess.headers.update({"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"],
                         "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]})
    lim = Limiter(a.rpm)
    log(f"pull: {len(units)} units, <= {a.rpm}/min (45/min inside 09:25-16:05 ET), {a.threads} threads")
    with ThreadPoolExecutor(a.threads) as ex_:
        futs = [ex_.submit(pull_unit, sess, lim, a.out, t, k, s, ym) for t, k, s, ym in units]
        tot = sum(f.result() for f in futs)
    json.dump({"requests_this_run": lim.n, "n429": lim.n429, "items_this_run": tot,
               "finished_et": f"{dt.datetime.now(ET):%Y-%m-%d %H:%M}"},
              open(os.path.join(a.out, "news_raw", f"pull_log_{int(time.time())}.json"), "w"))
    log(f"pull finished: {tot} items, {lim.n} requests, {lim.n429} x 429")


def load_raw(out: str) -> pd.DataFrame:
    rows = []
    for f in sorted(glob.glob(os.path.join(out, "news_raw", "*.jsonl"))):
        tag = os.path.basename(f)[0]
        for ln in open(f):
            x = json.loads(ln)
            x["pull_set"] = tag
            rows.append(x)
    return pd.DataFrame(rows)


def stage_split(a) -> None:
    raw = load_raw(a.out)
    n_raw = len(raw)
    raw = raw.drop_duplicates("id", keep="first")          # an item can be returned by two chunks only if multi-symbol
    raw["n_symbols"] = raw.symbols.map(len).astype("int16")
    df = raw.explode("symbols").rename(columns={"symbols": "symbol"})
    df["symbol"] = df["symbol"].astype(str)
    df["created_at"] = pd.to_datetime(df.created_at, utc=True)
    df["updated_at"] = pd.to_datetime(df.updated_at, utc=True)
    et = df.created_at.dt.tz_convert("America/New_York")
    df["et_date"] = et.dt.strftime("%Y-%m-%d")
    df = df.sort_values(["created_at", "id", "symbol"]).reset_index(drop=True)
    cols = ["id", "created_at", "updated_at", "symbol", "n_symbols", "headline", "url", "source", "pull_set",
            "et_date"]
    os.makedirs(os.path.join(a.out, "news"), exist_ok=True)
    for d, g in df.groupby("et_date"):
        g[cols].to_parquet(os.path.join(a.out, "news", f"{d}.parquet"), index=False)
    df[cols].to_parquet(os.path.join(a.out, "news_all.parquet"), index=False)
    log(f"split: raw rows {n_raw}, unique ids {raw.id.nunique()}, item-symbol rows {len(df)}, "
        f"ET dates {df.et_date.nunique()} ({df.et_date.min()}..{df.et_date.max()})")
    print("multi-symbol items:", int((raw.n_symbols > 1).sum()), "| updated_at != created_at:",
          int((pd.to_datetime(raw.updated_at, utc=True) != pd.to_datetime(raw.created_at, utc=True)).sum()))
    print("sources:", raw.source.value_counts().to_dict())
    mm = et.dt.minute
    print("stamp minute in :00-:05 or :30-:35:", f"{((mm % 30) <= 5).mean():.4f}")
    print(df.groupby(df.et_date.str[:7]).id.nunique().to_string())


def stage_check(a) -> None:
    """Skeptic item 2 input: same ids / stamps as the stored 2026-12-01..12-24 log (no price data)."""
    df = pd.read_parquet(os.path.join(a.out, "news_all.parquet"))
    U = set(universe()) | set(df.loc[df.pull_set == "x", "symbol"])
    st = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(os.path.join(
        ROOT, "research", "steady_1201", "newslog", "data", "news_*.csv")))], ignore_index=True)
    st["created_at"] = pd.to_datetime(st.created_at, utc=True)
    st["symbols"] = st.symbols.astype(str)
    st = st.drop_duplicates("id")
    pulled_syms = set(df.symbol)
    st_in = st[st.symbols.isin(U)]
    lo, hi = st.created_at.min(), st.created_at.max()
    mine = df[(df.created_at >= lo) & (df.created_at <= hi) & df.symbol.isin(set(st.symbols))].drop_duplicates("id")
    m = st_in.merge(df.drop_duplicates("id")[["id", "created_at", "headline"]], on="id", how="left",
                    suffixes=("_log", "_new"))
    found = m.created_at_new.notna()
    same = found & (m.created_at_log == m.created_at_new)
    res = {"stored_log_items": int(len(st)), "stored_log_items_on_pulled_symbols": int(len(st_in)),
           "found_in_repull": int(found.sum()), "missing_in_repull": int((~found).sum()),
           "same_stamp": int(same.sum()), "stamp_differs": int((found & ~same).sum()),
           "same_headline": int((found & (m.headline_log.fillna('') == m.headline_new.fillna(''))).sum()),
           "repull_items_same_window_same_symbols": int(len(mine)),
           "repull_only_not_in_log": int((~mine.id.isin(set(st.id))).sum()),
           "share_differ_or_missing": float(1 - same.sum() / max(len(m), 1)),
           "log_window_utc": [str(lo), str(hi)], "n_pulled_symbols": len(pulled_syms)}
    json.dump(res, open(os.path.join(a.out, "meta", "news_repull_check.json"), "w"), indent=1)
    print(json.dumps(res, indent=1))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["pull", "split", "check"])
    ap.add_argument("--out", required=True)
    ap.add_argument("--rpm", type=float, default=130.0)
    ap.add_argument("--threads", type=int, default=6)
    ap.add_argument("--extra", default=None)
    a = ap.parse_args()
    assert a.rpm <= 150
    os.makedirs(os.path.join(a.out, "meta"), exist_ok=True)
    {"pull": stage_pull, "split": stage_split, "check": stage_check}[a.stage](a)


if __name__ == "__main__":
    sys.exit(main())
