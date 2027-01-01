"""Educational only - not financial advice

KH-16 SKEPTIC LEAK, step 2: the bar proxy against real prints (Alpaca market data, GET only, SIP feed, paced
>= 1.25 s a request = under 48 a minute; keys from the environment, never printed or written).
Source label of everything written here: "Alpaca SIP trades / corporate actions sample" next to Live session bars.

  a) cash dividends with ex-date 2026-10-06..2026-12-23 (corporate-actions endpoint) -> 02_dividends.csv
  b) 60 intraday trips of liquid-universe names on the Live tier (seeded sample, half of them from D950 rows /
     names within 0.5% of the line): trades of the trip minute and of the minute before: is there a print at or
     under the line, what kind, which second
  c) 30 near-misses (day low within 0.5% ABOVE the line): any print at or under the line in the low minute that
     the bar left out
  d) 30 reference closes: the primary-listing closing print of the previous date against the daily-pack close
"""
from __future__ import annotations

import os
import sys
import time

import numpy as np
import pandas as pd
import requests

S = "/home/user/kh16-scratch"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skeptic_leak")
H = {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}
NREQ = 0
LAST = 0.0
# SIP sale conditions that do NOT update the consolidated high / low (and so cannot move a 1-minute bar's low)
NO_HL = set("BCGHIMNPQRTUVWZ47")      # avg price, cash, opening-detail, intraday-detail, odd lot, official close,
                                      # next day, prior ref, official open, seller, form T, ext hours, contingent,
                                      # avg price, sold out of seq, derivatively priced, qualified contingent


def get(url: str, params: dict) -> dict:
    global NREQ, LAST
    for attempt in range(4):
        wait = 1.25 - (time.time() - LAST)
        if wait > 0:
            time.sleep(wait)
        LAST = time.time(); NREQ += 1
        r = requests.get(url, headers=H, params=params, timeout=60)
        if r.status_code == 200:
            return r.json()
        if r.status_code == 429:
            time.sleep(20); continue
        time.sleep(3)
    raise RuntimeError(f"GET failed {r.status_code}")


def trades(sym: str, start: pd.Timestamp, end: pd.Timestamp, max_pages: int = 4) -> pd.DataFrame:
    out, tok = [], None
    for _ in range(max_pages):
        p = {"start": start.isoformat(), "end": end.isoformat(), "limit": 10000, "feed": "sip"}
        if tok:
            p["page_token"] = tok
        j = get(f"https://data.alpaca.markets/v2/stocks/{sym}/trades", p)
        out += j.get("trades") or []
        tok = j.get("next_page_token")
        if not tok:
            break
    d = pd.DataFrame(out)
    if len(d):
        d["t"] = pd.to_datetime(d.t, format="ISO8601")
        d["cond"] = d.c.apply(lambda c: "".join(x.strip() or "@" for x in c))
        d["hl_ok"] = d.cond.apply(lambda c: not (set(c) & NO_HL))
    return d


def ts(day: str, m: int) -> pd.Timestamp:
    return (pd.Timestamp(day + " 09:30", tz="America/New_York") + pd.Timedelta(minutes=int(m))).tz_convert("UTC")


def main() -> None:
    os.makedirs(OUT, exist_ok=True)
    rng = np.random.default_rng(20270101)
    # ---- a) dividends (skipped when the file exists: no repeated requests)
    rows, tok = [], None
    while not os.path.exists(OUT + "/02_dividends.csv"):
        p = {"types": "cash_dividend", "start": "2026-10-06", "end": "2027-01-31", "limit": 1000}
        if tok:
            p["page_token"] = tok
        j = get("https://data.alpaca.markets/v1/corporate-actions", p)
        rows += (j.get("corporate_actions") or {}).get("cash_dividends") or []
        tok = j.get("next_page_token")
        if not tok or NREQ > 60:
            break
    if rows:
        div = pd.DataFrame(rows)
        div = div[(div.ex_date >= "2026-10-06") & (div.ex_date <= "2026-12-23")]
        div.to_csv(OUT + "/02_dividends.csv", index=False)
        print("dividend rows", len(div), "requests", NREQ, "complete", not tok, flush=True)

    nm = pd.read_parquet(S + "/panel/holdout_outcomes_names.parquet",
                         columns=["session", "symbol", "tier", "in_uliq", "ref_ok", "pc", "line_px", "state", "t10",
                                  "odn_1000", "day_low", "m_daylow", "amb_band", "dn950_rank", "carry", "atr14"])
    nm = nm[(nm.tier == "live") & nm.in_uliq & nm.ref_ok]
    ses = pd.read_csv(S + "/panel/sessions.csv", keep_default_na=False)
    good = set(ses[ses.scored.astype(str) == "True"].session)
    nm = nm[nm.session.isin(good)]
    # ---- b) trips
    tr = nm[(nm.state == "INTRADAY") & (nm.t10 >= 20) & (nm.t10 <= 330)]
    pri = tr[(tr.amb_band) | ((tr.dn950_rank >= 1) & (tr.dn950_rank <= 25))]
    a = pri.sample(min(30, len(pri)), random_state=1)
    b = tr.drop(a.index).sample(30, random_state=2)
    out = []
    for x in (pd.concat([a, b]).itertuples() if not os.path.exists(OUT + "/02_trip_minute_trades.csv") else []):
        t0 = ts(x.session, x.t10)
        d = trades(x.symbol, t0 - pd.Timedelta(minutes=1), t0 + pd.Timedelta(minutes=1))
        rec = {"session": x.session, "symbol": x.symbol, "t10": x.t10, "line": x.line_px, "pc": x.pc,
               "day_low": x.day_low, "amb_band": x.amb_band, "n_trades": len(d)}
        if len(d):
            cur = d[d.t >= t0]; prev = d[d.t < t0]
            u = cur[cur.p <= x.line_px + 1e-9]
            ue = u[u.hl_ok]
            rec.update({"n_cur": len(cur), "n_under_all": len(u), "n_under_hl_ok": len(ue),
                        "sec_first_under_all": (u.t.min() - t0).total_seconds() if len(u) else np.nan,
                        "sec_first_under_hl_ok": (ue.t.min() - t0).total_seconds() if len(ue) else np.nan,
                        "shares_under_hl_ok": int(ue.s.sum()) if len(ue) else 0,
                        "min_px_hl_ok": cur[cur.hl_ok].p.min() if cur.hl_ok.any() else np.nan,
                        "prev_min_under_all": int((prev.p <= x.line_px + 1e-9).sum()),
                        "prev_min_under_hl_ok": int(((prev.p <= x.line_px + 1e-9) & prev.hl_ok).sum()),
                        "conds_under": ",".join(sorted(set(u.cond)))[:60]})
        out.append(rec)
    if out:
        pd.DataFrame(out).to_csv(OUT + "/02_trip_minute_trades.csv", index=False)
    print("trips done, requests", NREQ, flush=True)
    # ---- c) near-misses: low within 0.5% above the line, never reached
    nr = nm[(nm.t10 < 0) & (~nm.carry) & (nm.day_low > nm.line_px) & (nm.day_low <= 1.005 * nm.line_px)
            & (nm.m_daylow >= 0)]
    out = []
    for x in (nr.sample(min(30, len(nr)), random_state=3).itertuples() if not os.path.exists(OUT + "/02_near_miss_trades.csv") else []):
        t0 = ts(x.session, x.m_daylow)
        d = trades(x.symbol, t0, t0 + pd.Timedelta(minutes=1))
        rec = {"session": x.session, "symbol": x.symbol, "m_daylow": x.m_daylow, "line": x.line_px,
               "day_low": x.day_low, "n_trades": len(d)}
        if len(d):
            u = d[d.p <= x.line_px + 1e-9]
            rec.update({"n_under_all": len(u), "n_under_hl_ok": int(u.hl_ok.sum()),
                        "min_px_all": d.p.min(), "min_px_hl_ok": d[d.hl_ok].p.min() if d.hl_ok.any() else np.nan,
                        "conds_under": ",".join(sorted(set(u.cond)))[:60]})
        out.append(rec)
    if out:
        pd.DataFrame(out).to_csv(OUT + "/02_near_miss_trades.csv", index=False)
    print("near-misses done, requests", NREQ, flush=True)
    # ---- d) reference close against the primary closing print
    smp = pd.concat([a.head(15), b.head(15)])
    prev = dict(zip(ses.session, ses.daily_prev_date))
    out = []
    for x in smp.itertuples():
        pdte = prev[x.session]
        c0 = pd.Timestamp(pdte + " 15:59:55", tz="America/New_York").tz_convert("UTC")
        d = trades(x.symbol, c0, c0 + pd.Timedelta(seconds=125), max_pages=2)
        rec = {"session": x.session, "symbol": x.symbol, "prev_date": pdte, "pc_pack": x.pc, "n_trades": len(d)}
        if len(d):
            t16 = pd.Timestamp(pdte + " 16:00", tz="America/New_York").tz_convert("UTC")
            reg = d[(d.t < t16) & d.hl_ok]
            six = d[d.cond.str.contains("6")]
            mm = d[d.cond.str.contains("M")]
            rec.update({"close_print_6": six.sort_values("s").p.iloc[-1] if len(six) else np.nan,
                        "close_print_6_x": six.sort_values("s").x.iloc[-1] if len(six) else "",
                        "official_M": mm.p.iloc[-1] if len(mm) else np.nan,
                        "last_regular_before_1600": reg.p.iloc[-1] if len(reg) else np.nan})
        out.append(rec)
    pd.DataFrame(out).to_csv(OUT + "/02_reference_close_prints.csv", index=False)
    print("TOTAL Alpaca requests", NREQ)


if __name__ == "__main__":
    main()
