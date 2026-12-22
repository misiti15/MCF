"""earnings_cal_1222 steps 2-3: turn the crawled Alpaca news (crawl_news.py) into
  earnings_calendar.csv  symbol, event_ts_et, timing (BMO / INTRADAY / AMC / NONTRADING), reaction_date, headline, n_hl
  news_daily.csv.gz      symbol, session, n_news, n_earn   (news counted in the session it can first move the price:
                         before 16:00 ET on a trading day -> that session; later / weekend / holiday -> the next session)
for the MCF universe (universe.csv on mcf-data). Window 2026-04-29..2026-12-22 (the feed's first article in this account),
so the locked block 2024-11-01..2025-02-28 is never in range.

The feed tags many non-US tickers that collide with US symbols (e.g. 'AEP' = Atlas Engineered Products, 'AIR' = Airbus),
so an article counts for a symbol only when its headline names the company of that universe row (name_ok below).
An earnings event = a headline that reports results for a period (quarter / half / fiscal year), not a date notice,
dividend, trial readout or production update. Candidates within 45 days are one event; see pick().
    python research/earnings_cal_1222/build_calendar.py <raw_dir> <universe.csv> [<daily_bars.parquet>]
Educational only - not financial advice."""
import gzip
import json
import re
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from mcf.execution.market_calendar import is_trading_day, next_trading_day  # noqa: E402

LOCK = ("2024-11-01", "2025-02-28")
PERIOD = (r"(\bQ[1-4]\b|\b(first|second|third|fourth)[- ]quarter|\bquarter(ly)?\b|\bH[12]\b|\bhalf[- ]year|\binterim\b"
          r"|\bfiscal\b|\bfull[- ]year\b|\byear[- ]end(ed)?\b|\b20\d\d (financial )?results\b)")
REPORT = re.compile(r"(\b(reports?|announces?|posts?|releases?|delivers?|unveils?|records?|achieves?|beats?|misses?)\b.*"
                    r"\b(results|earnings|EPS|profit|loss|revenue|sales|performance)\b"
                    r"|\b(raises|lowers|cuts|reaffirms|updates|maintains)\b.*\b(following|after|on|with|amid)\b.*\b(results|earnings)\b"
                    r"|\b(earnings|EPS|revenue|sales|profit)\b.*\b(rises?|falls?|beats?|miss(es)?|tops?|declines?|grows?|jumps?|"
                    r"drops?|increases?|decreases?|surges?|slumps?|climbs?)\b|\bearnings (beat|miss)\b)", re.I)
PERIOD_RX = re.compile(PERIOD, re.I)
NOT_EVENT = re.compile(
    r"\b(to (report|announce|release|host|hold|present)|will (report|announce|release|host)|schedul\w*|release date|"
    r"earnings date|results date|date (for|of)|dates? set|sets? date|conference call|webcast|expected to|prepares|"
    r"earnings call|results call|planned|upcoming|timing|presentation|preliminary|scheduled?|preview|ahead of|dividend|distribution|phase [1-3i]+|trial|study|data|drill|assay|production results|"
    r"operational update|operating update|tender|annual general|meeting|price target|rating|upgrade|downgrade|"
    r"analysts?|estimates? for|investors? (await|eye)|what to expect|options|short interest|insider|stake|holding)\b",
    re.I)
SUFFIX = re.compile(r"\b(common stock|capital stock|ordinary shares?|class [a-z]|american depositary shares?|depositary shares?|ads|"
                    r"each representing.*|inc\.?|incorporated|corp\.?|corporation|company|co\.?|ltd\.?|limited|plc|"
                    r"n\.v\.?|s\.a\.?|ag|se|llc|l\.p\.?|lp|holdings?|group|the|new|\(the\)|units?|shares?)\b", re.I)
GENERIC = {"american", "first", "united", "general", "national", "international", "global", "royal", "western",
           "eastern", "southern", "northern", "pacific", "atlantic", "new", "great", "bank", "energy", "capital",
           "financial", "texas", "china", "us", "u.s.", "advanced", "applied", "digital", "health", "real", "trust"}


def name_tokens(name: str) -> list[str]:
    n = SUFFIX.sub(" ", re.sub(r"\.com\b", "", str(name or ""), flags=re.I)).replace(",", " ")
    return [t.lower() for t in re.findall(r"[A-Za-z0-9&'.\-]+", n) if len(t.strip(".-")) >= 2][:3]


def name_ok(headline: str, sym: str, toks: list[str]) -> bool:
    h = headline.lower()
    if re.search(rf"(^|[^A-Za-z0-9]){re.escape(sym)}([^A-Za-z0-9]|$)", headline) and len(sym) >= 3:
        return True                                   # "AMH Declares ..." style (ticker used as the name)
    if not toks:
        return False
    t0 = toks[0].strip(".'")
    if not re.search(rf"\b{re.escape(t0)}", h):
        return False
    if (t0 in GENERIC or len(t0) <= 3) and len(toks) > 1:
        return bool(re.search(rf"\b{re.escape(toks[1].strip('.'))}", h))
    return True


def session_of(ts: pd.Timestamp) -> tuple[str, str]:
    """(timing, reaction session) for an ET timestamp."""
    d = ts.date()
    m = ts.hour * 60 + ts.minute
    if not is_trading_day(d):
        return "NONTRADING", next_trading_day(d, 1).isoformat()
    if m < 570:
        return "BMO", d.isoformat()
    if m < 960:
        return "INTRADAY", d.isoformat()
    return "AMC", next_trading_day(d, 1).isoformat()


def pick(sym, cl, vr):
    cands, cnt = {}, {}
    for r in cl:
        cands.setdefault(r.session, r)
        cnt[r.session] = cnt.get(r.session, 0) + 1
    v = {d: vr.get((sym, d)) for d in cands}
    have = {d: x for d, x in v.items() if x is not None and x == x}
    if have:
        d = max(have, key=have.get); how = "volume"
    else:
        d = min(cands, key=lambda k: (-cnt[k], k)); how = "most_headlines"
    r = cands[d]
    x = have.get(d)
    return {"symbol": sym, "event_ts_et": r.ts.strftime("%Y-%m-%d %H:%M"), "timing": r.timing, "reaction_date": d,
            "headline": r.headline[:160], "n_hl": len(cl), "n_cand_sessions": len(cands), "picked_by": how,
            "react_vol_ratio": round(float(x), 2) if x is not None else None,
            "vol_confirmed": bool(x is not None and x >= 1.5)}


def main():
    raw, uni = Path(sys.argv[1]), pd.read_csv(sys.argv[2])
    names = dict(zip(uni.symbol.astype(str), uni.name))
    toks = {s: name_tokens(n) for s, n in names.items()}
    seen, rows = set(), []
    for f in sorted(raw.glob("news_*.jsonl")):
        for line in f.open():
            a = json.loads(line)
            if a["id"] in seen:
                continue
            seen.add(a["id"])
            ts = pd.Timestamp(a["created_at"]).tz_convert("America/New_York")
            h = a["headline"] or ""
            is_e = bool(REPORT.search(h) and PERIOD_RX.search(h) and not NOT_EVENT.search(h))
            for s in a["symbols"] or []:
                if s in toks:
                    rows.append((s, ts, h, is_e, name_ok(h, s, toks[s])))
    A = pd.DataFrame(rows, columns=["symbol", "ts", "headline", "is_earn", "name_ok"])
    print(f"articles {len(seen)}, universe symbol-tags {len(A)}, name-matched {A.name_ok.sum()} "
          f"({A.name_ok.mean():.1%}), earnings headlines matched {(A.is_earn & A.name_ok).sum()}", flush=True)
    tm = A.ts.map(session_of)
    A["timing"], A["session"] = [t for t, _ in tm], [s for _, s in tm]
    assert not ((A.session >= LOCK[0]) & (A.session <= LOCK[1])).any()
    # earnings events: candidates within 45 days of a cluster's first candidate are one quarter's event. The feed has
    # stale / early items (e.g. a rehash of last quarter), so the event is the candidate whose reaction session has the
    # biggest volume spike (daily bars, volume / prior 20-session average) when bars exist, else the session with the most
    # candidate headlines (ties: earliest).
    E = A[A.is_earn & A.name_ok].sort_values(["symbol", "ts"])
    vr = {}
    if len(sys.argv) > 3 and Path(sys.argv[3]).exists():
        D = pd.read_parquet(sys.argv[3]).sort_values(["symbol", "date"])
        D["date"] = pd.to_datetime(D.date).dt.strftime("%Y-%m-%d")
        D["vr"] = D.volume / D.groupby("symbol").volume.transform(lambda v: v.shift(1).rolling(20, min_periods=10).mean())
        vr = dict(zip(zip(D.symbol, D.date), D.vr))
    ev = []
    for s, g in E.groupby("symbol"):
        cl = []
        for r in g.itertuples():
            if cl and (r.ts - cl[0].ts).days < 45:
                cl.append(r); continue
            if cl:
                ev.append(pick(s, cl, vr))
            cl = [r]
        if cl:
            ev.append(pick(s, cl, vr))
    C = pd.DataFrame(ev)
    # share classes of one company (same name tokens, e.g. GOOG / GOOGL) share its events when a class has none
    by_name = {}
    for sy, t in toks.items():
        if t and not re.search(r"preferred|depositary shares representing|warrant|notes|rights?\b|units?\b", str(names[sy]), re.I):
            by_name.setdefault(tuple(t), []).append(sy)
    extra = []
    for sibs in (v for v in by_name.values() if len(v) > 1):
        have = C[C.symbol.isin(sibs)]
        for sy in sibs:
            if len(have) and sy not in set(have.symbol):
                src = have[have.symbol == have.symbol.iloc[0]].copy()
                src["picked_by"] = src.picked_by + "+sibling:" + src.symbol
                src["symbol"] = sy
                extra.append(src)
    if extra:
        C = pd.concat([C] + extra, ignore_index=True).sort_values(["symbol", "reaction_date"]).reset_index(drop=True)
    C.to_csv(HERE / "earnings_calendar.csv", index=False)
    # per symbol-session news counts (name-matched articles only; raw tag counts beside them)
    N = (A.groupby(["symbol", "session"]).agg(n_tagged=("name_ok", "size"), n_news=("name_ok", "sum"),
                                              n_earn=("is_earn", lambda x: int((x & A.loc[x.index, "name_ok"]).sum())))
         .reset_index())
    with gzip.open(HERE / "news_daily.csv.gz", "wt") as fh:
        N.to_csv(fh, index=False)
    print(f"events {len(C)} on {C.symbol.nunique()} symbols; timing {C.timing.value_counts().to_dict()}; "
          f"news_daily rows {len(N)}", flush=True)


if __name__ == "__main__":
    main()
