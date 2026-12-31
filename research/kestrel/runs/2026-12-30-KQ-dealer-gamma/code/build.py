"""KQ-05 dealer gamma - step 2: build oi.csv.gz, spy_1min.csv.gz, facts.csv, build_stats.json
from data/raw/ (written by fetch.py).

Educational only - not financial advice.

Data builder only: NO gamma estimate and NO afternoon outcome is computed here. facts.csv
holds decision-time inputs (known by 09:50 ET of the session) and neutral calendar flags.
"""
from __future__ import annotations

import calendar as pycal
import datetime as dt
import json
from collections import Counter
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

RUN = Path(__file__).resolve().parents[1]
DATA = RUN / "data"
RAW = DATA / "raw"
ET = ZoneInfo("America/New_York")
LOCK_A, LOCK_B = "2024-11-01", "2025-02-28"
THIN = 50  # fewer distinct strikes with OI > 0 than this = thin coverage


def locked(d: str) -> bool:
    return LOCK_A <= d <= LOCK_B


def third_friday(y: int, m: int) -> dt.date:
    c = pycal.Calendar().itermonthdates(y, m)
    fr = [d for d in c if d.month == m and d.weekday() == 4]
    return fr[2]


def main() -> None:
    stats: dict = {}
    cal = json.loads((RAW / "calendar_0.json").read_text()) + json.loads((RAW / "calendar_1.json").read_text())
    cal = pd.DataFrame(cal)[["date", "open", "close"]].rename(columns={"date": "session"})
    assert not cal.session.map(locked).any()
    assert cal.session.is_monotonic_increasing and cal.session.is_unique
    sessions = cal.session.tolist()
    sess_set = set(sessions)
    stats["sessions"] = len(sessions)
    stats["sessions_part1_2024"] = int((cal.session < LOCK_A).sum())
    stats["sessions_part2_2025_26"] = int((cal.session > LOCK_B).sum())

    # ---------------- 1-minute bars ----------------
    rows = []
    for i in (0, 1):
        rows += json.loads((RAW / f"minute_{i}.json").read_text())
    m = pd.DataFrame(rows, columns=["t", "o", "h", "l", "c", "v"])
    stats["minute_bars_fetched_all_hours"] = len(m)
    ts = pd.to_datetime(m.t, utc=True).dt.tz_convert(ET)  # DST handled by the tz database
    m["session"] = ts.dt.strftime("%Y-%m-%d")
    m["minute"] = ts.dt.strftime("%H:%M")
    assert not m.session.map(locked).any(), "locked-block bar found"
    m = m.merge(cal, on="session", how="inner")
    m = m[(m.minute >= m.open) & (m.minute <= m.close)]  # bar start 09:30 .. the closing minute (16:00 / 13:00)
    m = m.sort_values(["session", "minute"])
    assert not m.duplicated(["session", "minute"]).any()
    m[["session", "minute", "o", "h", "l", "c", "v"]].to_csv(DATA / "spy_1min.csv.gz", index=False, compression="gzip")
    stats["minute_bars_regular_hours"] = len(m)

    g = m.groupby("session")
    nb = g.size().reindex(sessions).fillna(0).astype(int)
    half = cal[cal.close != "16:00"]
    stats["half_days"] = {r.session: {"close_et": r.close, "bars": int(nb[r.session])} for r in half.itertuples()}
    full = cal[cal.close == "16:00"].session
    stats["full_day_bar_counts"] = {str(k): int(v) for k, v in Counter(nb[full]).items()}
    stats["full_days_not_390_391"] = {s: int(nb[s]) for s in full if nb[s] not in (390, 391)}
    stats["half_days_not_210_211"] = {s: int(nb[s]) for s in half.session if nb[s] not in (210, 211)}
    stats["sessions_without_bars"] = [s for s in sessions if nb[s] == 0]

    # ---------------- daily bars ----------------
    def daily(adj: str) -> pd.DataFrame:
        out = []
        for i in (0, 1):
            for b in json.loads((RAW / f"daily_{adj}_{i}.json").read_text()):
                out.append({"date": b["t"][:10], "part": i, "o": b["o"], "c": b["c"]})
        d = pd.DataFrame(out).sort_values("date").reset_index(drop=True)
        assert not d.date.map(locked).any() and d.date.is_unique
        return d

    draw, dadj = daily("raw"), daily("all")
    assert draw.date.tolist() == dadj.date.tolist()
    stats["daily_bars"] = len(draw)
    stats["daily_first"], stats["daily_last"] = draw.date.iloc[0], draw.date.iloc[-1]
    # prior close: previous row of the SAME part only (part 2 restarts on 2025-03-03 -> missing there)
    draw["prior_close"] = draw.groupby("part").c.shift(1)
    draw["prior_session"] = draw.groupby("part").date.shift(1)
    # trailing 20-session realised vol known at D's open: sample stdev of the 20 daily log returns of the
    # dividend+split adjusted close ending at the close of D-1, x sqrt(252). Per part, so it restarts.
    dadj["lr"] = dadj.groupby("part").c.transform(lambda s: np.log(s).diff())
    dadj["rv20"] = dadj.groupby("part").lr.transform(lambda s: s.rolling(20, min_periods=20).std(ddof=1).shift(1))
    dadj["rv20"] = dadj.rv20 * np.sqrt(252)
    d = draw.merge(dadj[["date", "rv20"]], on="date").set_index("date")
    missing_daily = [s for s in sessions if s not in d.index]
    stats["sessions_without_daily_bar"] = missing_daily

    # ---------------- option open interest ----------------
    oi_rows = []
    roots, styles, sizes, exp_mismatch, dup, nonstd = Counter(), Counter(), Counter(), 0, 0, 0
    for s in sessions:
        cs = json.loads((RAW / "contracts" / f"{s}.json").read_text())
        seen = set()
        for c in cs:
            roots[c["root_symbol"]] += 1
            styles[c["style"]] += 1
            sizes[c["size"]] += 1
            if c["root_symbol"] != "SPY":  # adjusted / non-standard deliverable (root 1SPY): dropped
                nonstd += 1
                continue
            if c["expiration_date"] != s:
                exp_mismatch += 1
                continue
            if c["symbol"] in seen:
                dup += 1
                continue
            seen.add(c["symbol"])
            oi = c["open_interest"]
            oi_rows.append({"session": s, "type": c["type"], "strike": float(c["strike_price"]),
                            "open_interest": (int(oi) if oi is not None else None),
                            "open_interest_date": c["open_interest_date"]})
    oi = pd.DataFrame(oi_rows)
    oi["open_interest"] = oi.open_interest.astype("Int64")
    assert not oi.duplicated(["session", "type", "strike"]).any()
    stats["contracts_fetched"] = len(oi)
    stats["contracts_oi_date_after_session"] = int((oi.open_interest_date.notna() & (oi.open_interest_date > oi.session)).sum())
    # LOCKED-BLOCK GUARD: OI rows whose open_interest_date lies in 2024-11-01..2025-02-28 are data dated
    # inside the locked block (session 2025-03-03: OI stamped 2025-02-28). They are blanked, not saved.
    lk = oi.open_interest_date.notna() & oi.open_interest_date.map(lambda x: isinstance(x, str) and locked(x))
    stats["oi_rows_blanked_locked_date"] = int(lk.sum())
    stats["oi_sessions_blanked_locked_date"] = sorted(oi.session[lk].unique().tolist())
    oi.loc[lk, "open_interest"] = pd.NA
    oi.loc[lk, "open_interest_date"] = "LOCKED"
    oi = oi.sort_values(["session", "type", "strike"])
    oi.to_csv(DATA / "oi.csv.gz", index=False, compression="gzip")
    # label convention of open_interest_date vs the session D
    prev_of = dict(zip(d.index, d.prior_session))
    def conv(r):
        od = r.open_interest_date
        if not isinstance(od, str):
            return "no OI reported"
        if od == "LOCKED":
            return "locked (blanked)"
        if od > r.session:
            return "AFTER D"
        if od == r.session:
            return "same day (D)"
        if od == prev_of.get(r.session):
            return "prior session (D-1)"
        return "older than D-1"
    oi["conv"] = oi.apply(conv, axis=1)
    stats["oi_date_vs_session"] = oi.conv.value_counts().to_dict()
    old = oi[oi.conv == "older than D-1"]
    stats["older_than_D1_rows_with_oi_gt0"] = int((old.open_interest.fillna(0) > 0).sum())
    stats["older_than_D1_sessions"] = sorted(old.session.unique().tolist())
    byc = oi[oi.open_interest.fillna(0) > 0].groupby("session").conv.agg(lambda x: "+".join(sorted(set(x))))
    stats["sessions_by_oi_date_convention_oi_gt0"] = byc.value_counts().to_dict()
    stats["oi_date_vs_session_by_month"] = {k: v.value_counts().to_dict() for k, v in oi.groupby(oi.session.str[:7]).conv}
    stats["contracts"] = len(oi)
    stats["contracts_with_oi_reported"] = int(oi.open_interest.notna().sum())
    stats["contracts_with_oi_gt0"] = int((oi.open_interest.fillna(0) > 0).sum())
    stats["nonstandard_root_dropped"] = nonstd
    stats["root_symbols"], stats["styles"], stats["sizes"] = dict(roots), dict(styles), dict(sizes)
    stats["expiry_mismatch_dropped"], stats["duplicate_symbols_dropped"] = exp_mismatch, dup

    pos = oi[oi.open_interest.fillna(0) > 0]
    agg = pd.DataFrame(index=sessions)
    agg["n_contracts"] = oi.groupby("session").size()
    agg["n_contracts_oi"] = pos.groupby("session").size()
    agg["n_strikes_oi"] = pos.groupby("session").strike.nunique()
    agg["n_call_strikes_oi"] = pos[pos.type == "call"].groupby("session").size()
    agg["n_put_strikes_oi"] = pos[pos.type == "put"].groupby("session").size()
    agg["call_oi_total"] = pos[pos.type == "call"].groupby("session").open_interest.sum()
    agg["put_oi_total"] = pos[pos.type == "put"].groupby("session").open_interest.sum()
    agg = agg.fillna(0).astype(int)
    agg["oi_date_convention"] = byc.reindex(sessions).fillna("none")
    agg["oi_locked"] = [int(s in set(stats["oi_sessions_blanked_locked_date"])) for s in sessions]
    agg["oi_thin"] = (agg.n_strikes_oi < THIN).astype(int)
    stats["sessions_no_contracts"] = agg.index[agg.n_contracts == 0].tolist()
    stats["sessions_no_oi"] = agg.index[agg.n_strikes_oi == 0].tolist()
    stats["sessions_thin_oi_lt50_strikes"] = {s: int(agg.n_strikes_oi[s]) for s in agg.index[agg.oi_thin == 1]}
    q = agg.n_contracts.describe()
    stats["contracts_per_session"] = {k: float(q[k]) for k in ("min", "25%", "50%", "75%", "max")}
    q = agg.n_strikes_oi.describe()
    stats["strikes_with_oi_per_session"] = {k: float(q[k]) for k in ("min", "25%", "50%", "75%", "max")}

    # ---------------- facts ----------------
    mi = m.set_index(["session", "minute"])
    facts = []
    opex = set()
    for y in (2024, 2025, 2026):
        for mo in range(1, 13):
            tf = third_friday(y, mo)
            # a holiday on the third Friday moves the monthly expiry to the session before it
            for back in range(0, 4):
                cand = str(tf - dt.timedelta(days=back))
                if cand in sess_set:
                    opex.add(cand)
                    break
    for i, s in enumerate(sessions):
        day = dt.date.fromisoformat(s)
        b = m[(m.session == s) & (m.minute >= "09:30") & (m.minute <= "09:49")]
        has = lambda mm: (s, mm) in mi.index
        nxt = sessions[i + 1] if i + 1 < len(sessions) else None
        # 2024-10-31 is the last calendar day of its month; 2026-12-29 is followed by sessions on 12-30 / 12-31
        last_of_month = int(s == "2024-10-31" or (nxt is not None and nxt[:7] != s[:7]))
        r = {
            "session": s,
            "weekday": day.strftime("%a"),
            "close_time_et": cal.close[i],
            "is_half_day": int(cal.close[i] != "16:00"),
            "is_monthly_opex": int(s in opex),
            "is_quarterly_opex": int(s in opex and day.month in (3, 6, 9, 12)),
            "is_last_session_of_month": last_of_month,
            "prior_session": d.prior_session.get(s) if s in d.index else None,
            "prior_close": d.prior_close.get(s) if s in d.index else None,
            "open_official": d.o.get(s) if s in d.index else None,
            "open_0930": mi.o[(s, "09:30")] if has("09:30") else None,
            "px_0950": mi.c[(s, "09:49")] if has("09:49") else None,
            "open_0950_bar": mi.o[(s, "09:50")] if has("09:50") else None,
            "high_0930_0950": b.h.max() if len(b) else None,
            "low_0930_0950": b.l.min() if len(b) else None,
            "vol_0930_0950": int(b.v.sum()) if len(b) else None,
            "n_bars_0930_0950": len(b),
            "rv20_ann": round(float(d.rv20[s]), 6) if s in d.index and pd.notna(d.rv20[s]) else None,
            "n_bars_rth": int(nb[s]),
        }
        r.update(agg.loc[s].to_dict())
        facts.append(r)
    f = pd.DataFrame(facts)
    # guard: a prior session must be the immediately preceding NYSE session and never in the locked block
    ps = f.prior_session.dropna()
    assert not ps.map(locked).any()
    f.to_csv(DATA / "facts.csv", index=False)
    stats["facts_rows"] = len(f)
    stats["facts_columns"] = f.columns.tolist()
    stats["prior_close_missing"] = f.session[f.prior_close.isna()].tolist()
    stats["rv20_missing_n"] = int(f.rv20_ann.isna().sum())
    stats["rv20_missing_range"] = [f.session[f.rv20_ann.isna()].min(), f.session[f.rv20_ann.isna()].max()]
    stats["n_bars_0930_0950_not_20"] = {r.session: int(r.n_bars_0930_0950) for r in f.itertuples() if r.n_bars_0930_0950 != 20}
    stats["monthly_opex_sessions"] = sorted(s for s in opex if s in sess_set)
    stats["weekday_counts"] = f.weekday.value_counts().to_dict()
    # sanity: official open vs first 1-minute bar open; official close of D-1 vs last 1-minute bars
    stats["open_official_vs_0930_bar_max_abs_diff"] = float((f.open_official - f.open_0930).abs().max())
    rc = (RAW / "request_counts.json")
    if rc.exists():
        stats["api_requests"] = json.loads(rc.read_text())
    (DATA / "build_stats.json").write_text(json.dumps(stats, indent=1, default=str))
    print(json.dumps({k: v for k, v in stats.items() if k not in ("oi_date_vs_session_by_month", "facts_columns",
                                                                    "monthly_opex_sessions")}, indent=1, default=str))


if __name__ == "__main__":
    main()
