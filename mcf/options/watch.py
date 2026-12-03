"""Options WATCH alerts (owner 2026-12-02): email when a good intraday option move looks like it is getting ready.

A WATCH alert only: no orders, no trading endpoints (market data GETs on data.alpaca.markets via mcf.options.data).
It is NOT a validated strategy - every email says "Unvalidated research watch alert - not a trade signal. Educational
only - not financial advice."

Schedule (.github/workflows/options_watch.yml): every 15 minutes 09:45-12:00 ET on market days (`watch`), and once
after 16:00 ET (`eod`: fills in what happened after each alert, mcf/options/outcomes.py).

Rule: config/options_watch.json (interim rule of 2026-12-02; the research spec replaces that file, same keys):
  1. Candidates: the `core` liquid optionable names plus the top `inplay.top_n` in-play names (|gap| and RVOL ranks
     from SIP snapshots of the liquid part of data/universe.csv).
  2. Direction: the SR-R10F in-play momentum inputs (mcf/strategies/steady_research.features, bars closed before the
     decision): strength vs sector / SPY, return since open, VWAP side, opening-range (09:30-09:44) break. Score
     S = mean(clip(z_strength)/3, clip(z_ret)/3, clip(vwap)/3, orb); fires when |S| >= theta and all four agree.
  3. Contract: calls for long, puts for short; |delta| delta_min..delta_max (closest to delta_target), DTE
     dte_min..dte_max (no 0 DTE by default); liquidity gate on today's live snapshot (spread <= max_spread_pct of mid,
     max_spread_pct_etf for ETFs; today's or the previous session's contract volume above a minimum).
  4. Earnings (owner 2026-12-03): no stock with an earnings report in the next 5 trading days, nor within 2
     trading days after one (config "earnings"; ETFs exempt; no calendar = no stock alerts).
  5. Dedupe: one alert per name per day; at most alerts.max_emails_per_day emails; names that fire together share
     one email. Names past the cap are still logged (emailed = false) so they can be judged later.
  6. Email switch: "email_enabled" in config/options_watch.json (owner 2026-12-02: "Turn on the options alert emails
     only") lets these alert emails and the eod recap send while the global pause (report.email_enabled: false)
     keeps every other MCF email held. false / absent = the global pause applies (email_gate).
State (branch mcf-data-options-watch): alerts/<day>.jsonl, emails/<day>.jsonl, scans/<day>.jsonl,
outcomes/<day>.jsonl, outcomes.csv. Educational only - not financial advice."""

from __future__ import annotations

import argparse
import json
import math
import os
from datetime import date, datetime, time, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

from . import data as D

DISCLAIMER = "Unvalidated research watch alert — not a trade signal. Educational only — not financial advice."
PLAN_LABEL = "Suggested plan, unvalidated"
NY = "America/New_York"
ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "config" / "options_watch.json"
SPY = "SPY"


# ---------------------------------------------------------------- config / clock
def load_config(path: str | os.PathLike | None = None) -> dict:
    return json.loads(Path(path or CONFIG).read_text())


def _hm(s: str) -> time:
    h, m = str(s).split(":")[:2]
    return time(int(h), int(m))


def in_window(now_et: pd.Timestamp, cfg: dict) -> bool:
    from ..execution.market_calendar import is_trading_day   # offline holiday list, no calendar call

    a, b = (_hm(x) for x in cfg.get("window_et", ["09:44", "12:05"]))
    return is_trading_day(now_et.date()) and a <= now_et.time() <= b


def time_exit(day, cfg: dict) -> time:
    """The plan's time exit: plan.time_exit, but 30 minutes before a known early close (e.g. 13:00 -> 12:30)."""
    from ..execution.market_calendar import session_close

    t = _hm(cfg.get("plan", {}).get("time_exit", "15:30"))
    c = session_close(str(day), use_http=False)
    return min(t, (datetime.combine(date(2000, 1, 3), c) - timedelta(minutes=30)).time())


# ---------------------------------------------------------------- candidates
def inplay_names(cfg: dict, now_et: pd.Timestamp, getter=None, universe: pd.DataFrame | None = None) -> list[dict]:
    """Top in-play names (|gap| and RVOL vs the previous session's volume pace) among the liquid universe."""
    ip = cfg.get("inplay") or {}
    if not ip.get("enabled", True):
        return []
    if universe is None:
        f = ROOT / ip.get("universe_file", "data/universe.csv")
        if not f.exists():
            return []
        universe = pd.read_csv(f)
    u = universe[(universe["price"] >= ip.get("min_price", 20)) & (universe["adv"] >= ip.get("min_adv_usd", 1e8))]
    u = u.sort_values("adv", ascending=False).head(int(ip.get("max_universe", 800)))
    skip = set(cfg.get("core", [])) | set(cfg.get("etfs", []))
    syms = [s for s in u["symbol"].astype(str) if s not in skip and "." not in s and "/" not in s]
    if not syms:
        return []
    snap = D.stock_snapshots(syms, getter=getter)
    if snap.empty:
        return []
    mins = max(1.0, min(390.0, (now_et - now_et.normalize() - pd.Timedelta(hours=9, minutes=30)).total_seconds() / 60))
    snap = snap.assign(gap_pct=(snap["open"] / snap["prev_close"] - 1) * 100,
                       rvol=snap["volume_today"] / (snap["prev_volume"] * mins / 390).replace(0, np.nan))
    snap = snap[(snap["gap_pct"].abs() >= ip.get("min_abs_gap_pct", 2.0)) | (snap["rvol"] >= ip.get("min_rvol", 1.5))]
    if snap.empty:
        return []
    snap = snap.assign(score=snap["gap_pct"].abs().rank(pct=True) + snap["rvol"].rank(pct=True))
    snap = snap.sort_values(["score", "symbol"], ascending=[False, True]).head(int(ip.get("top_n", 6)))
    return [dict(symbol=r.symbol, gap_pct=float(r.gap_pct), rvol=float(r.rvol) if r.rvol == r.rvol else None)
            for r in snap.itertuples()]


# ---------------------------------------------------------------- direction
def score(f: dict, cfg: dict, is_etf: bool) -> dict:
    """Score one feature row (steady_research.features output). Returns side (+1 / -1 / 0), S and the reasons."""
    sc = cfg.get("signal") or {}
    clip = float(sc.get("clip", 3.0))
    g = max(int(f["g"]), 1)
    if f["sym"] == SPY:
        z_str, vs = f["z_ret"], "own trend (SPY)"
    elif is_etf:
        z_str, vs = f["rs_spy"] / (f["sig"] * math.sqrt(g)), "SPY"
    else:
        z_str, vs = f["z_rs"], f.get("sector") or SPY
    comps = {"strength": float(np.clip(z_str, -clip, clip) / clip), "ret": float(np.clip(f["z_ret"], -clip, clip) / clip),
             "vwap": float(np.clip(f["vwap"], -clip, clip) / clip), "orb": float(f["orb"])}
    S = float(np.mean(list(comps.values())))
    side = int(np.sign(S))
    out = {"S": S, "side": 0, "z_strength": float(z_str), "vs": vs, "comps": comps, "fail": None}
    if side == 0:
        out["fail"] = "no direction"
        return out
    if not all(np.sign(v) == side for v in comps.values()):
        out["fail"] = "inputs disagree" if comps["orb"] != 0 else "inside the opening range"
    elif abs(S) < float(sc.get("theta", 0.5)):
        out["fail"] = f"|S| {abs(S):.2f} < theta"
    elif abs(z_str) < float(sc.get("min_abs_z_strength", 0)):
        out["fail"] = "strength too small"
    elif abs(f["z_ret"]) < float(sc.get("min_abs_z_ret", 0)):
        out["fail"] = "return since open too small"
    elif abs(f["vwap"]) < float(sc.get("min_abs_vwap", 0)):
        out["fail"] = "too close to VWAP"
    else:
        out["side"] = side
    return out


def reasons(f: dict, s: dict, gap_pct: float | None = None) -> list[str]:
    side = s["side"] or int(np.sign(s["S"]))
    out = [f"return since open {f['ret_o'] * 100:+.2f}% (z {f['z_ret']:+.1f})"]
    if f["sym"] != SPY:
        rel = f["rs_spy"] if s["vs"] == SPY else f["rs_sec"]
        out.append(f"{'stronger' if side > 0 else 'weaker'} than {s['vs']}: {rel * 100:+.2f}% (z {s['z_strength']:+.1f})")
    out.append(f"{'above' if f['vwap'] > 0 else 'below'} VWAP ({f['vwap']:+.1f} sigma30)")
    out.append(f"broke the opening-range {'high' if f['orb'] > 0 else 'low'} (09:30-09:44)")
    out.append(f"score S {s['S']:+.2f}")
    if gap_pct is not None:
        out.append(f"gap {gap_pct:+.1f}%")
    return out


# ---------------------------------------------------------------- contract
def liquidity_fail(row: dict, cfg: dict, is_etf: bool) -> str | None:
    """None when the contract passes the liquidity gate, else the reason."""
    c = cfg.get("contract") or {}
    mx = float(c.get("max_spread_pct_etf", 3.0) if is_etf else c.get("max_spread_pct", 5.0))
    if not (row.get("bid", 0) > 0 and row.get("ask", 0) > 0) or not row.get("mid") == row.get("mid"):
        return "no two-sided quote"
    if row["bid"] < float(c.get("min_bid", 0.10)):
        return f"bid {row['bid']:.2f} < min_bid"
    if not row.get("spr_pct") == row.get("spr_pct") or row["spr_pct"] > mx:
        return f"spread {row.get('spr_pct', float('nan')):.1f}% > {mx:g}% of mid"
    if row.get("day_vol", 0) < float(c.get("min_volume_today", 50)) and \
            row.get("prev_vol", 0) < float(c.get("min_volume_prev_day", 200)):
        return f"volume today {row.get('day_vol', 0):.0f} / prev day {row.get('prev_vol', 0):.0f} below minimum"
    return None


def select_contract(chain: pd.DataFrame, side: int, cfg: dict, is_etf: bool) -> tuple[dict | None, str]:
    """Pick the contract: calls for long, puts for short; |delta| in range closest to the target; DTE in range
    (0 DTE only with allow_0dte); must pass the liquidity gate. Returns (row, '') or (None, reason)."""
    c = cfg.get("contract") or {}
    if chain is None or chain.empty:
        return None, "empty option chain"
    lo, hi, tgt = float(c.get("delta_min", 0.6)), float(c.get("delta_max", 0.7)), float(c.get("delta_target", 0.65))
    dmin = int(c.get("dte_min", 3))
    if not c.get("allow_0dte", False):
        dmin = max(dmin, 1)
    x = chain[(chain["type"] == ("C" if side > 0 else "P")) & chain["dte"].between(dmin, int(c.get("dte_max", 14)))]
    x = x[pd.to_numeric(x["delta"], errors="coerce").abs().between(lo, hi)]
    if x.empty:
        return None, f"no {'call' if side > 0 else 'put'} with |delta| {lo:g}-{hi:g} and DTE {dmin}-{c.get('dte_max', 14)}"
    x = x.assign(_d=(x["delta"].abs() - tgt).abs()).sort_values(["_d", "spr_pct", "dte"])
    first_fail = None
    for r in x.to_dict("records"):
        why = liquidity_fail(r, cfg, is_etf)
        if why is None:
            r.pop("_d", None)
            return r, ""
        first_fail = first_fail or f"{r['symbol']}: {why}"
    return None, f"liquidity gate: {first_fail}"


def plan(spot: float, atr: float, side: int, contract: dict | None, cfg: dict, day) -> dict:
    p = cfg.get("plan") or {}
    stop = spot - side * float(p.get("stop_atr", 0.5)) * atr
    target = spot + side * float(p.get("target_atr", 1.0)) * atr
    out = {"stop": round(stop, 2), "target": round(target, 2), "atr": round(atr, 4),
           "time_exit": time_exit(day, cfg).strftime("%H:%M")}
    if contract:
        d, g = float(contract.get("delta") or 0), float(contract.get("gamma") or 0)
        mid = float(contract["mid"])
        for k, lvl in (("opt_at_stop", stop), ("opt_at_target", target)):
            dS = lvl - spot
            out[k] = round(max(0.0, mid + d * dS + 0.5 * g * dS * dS), 2)
        k, a = float(contract["strike"]), float(contract["ask"])
        be = k + a if side > 0 else k - a
        out["breakeven_expiry"] = round(be, 2)
        out["breakeven_move_pct"] = round((be / spot - 1) * 100, 2)
        sp = float(contract["ask"]) - float(contract["bid"])
        out["spread_underlying_move"] = round(sp / abs(d), 2) if d else None
    return out


# ---------------------------------------------------------------- state
def _jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(l) for l in path.read_text().splitlines() if l.strip()]


def _append(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a") as fh:
        for r in rows:
            fh.write(json.dumps(r, default=str, sort_keys=True) + "\n")


def alerted_today(state_dir: Path, day: str) -> set[str]:
    return {a["symbol"] for a in _jsonl(Path(state_dir) / "alerts" / f"{day}.jsonl")}


def emails_today(state_dir: Path, day: str) -> int:
    return len(_jsonl(Path(state_dir) / "emails" / f"{day}.jsonl"))


def dedupe_and_cap(fired: list[dict], already: set[str], emails_sent: int, cfg: dict) -> tuple[list[dict], list[dict]]:
    """(emailed, logged_only): one alert per name per day; at most max_emails_per_day emails (this run's names share
    one email, strongest |S| first, max_names_per_email); the rest are logged with emailed = false."""
    a = cfg.get("alerts") or {}
    seen, new = set(already), []
    for f in sorted(fired, key=lambda r: (-abs(r["S"]), r["symbol"])):
        if f["symbol"] not in seen:
            seen.add(f["symbol"])
            new.append(f)
    if emails_sent >= int(a.get("max_emails_per_day", 3)):
        return [], new
    k = int(a.get("max_names_per_email", 6))
    return new[:k], new[k:]


# ---------------------------------------------------------------- email
def _money(x) -> str:
    return "-" if x is None or x != x else f"${x:,.2f}"


def alert_text(a: dict) -> str:
    c, p = a.get("contract") or {}, a.get("plan") or {}
    side = "LONG (calls)" if a["side"] > 0 else "SHORT (puts)"
    L = [f"{a['symbol']} - {side} - underlying {_money(a['spot'])} at {a['time_et']} ET"
         + (" [in-play]" if a.get("inplay") else ""),
         "  Why: " + "; ".join(a.get("reasons") or [])]
    if c:
        L.append(f"  Contract: {c['symbol']} ({'call' if c['type'] == 'C' else 'put'} {c['strike']:g}, expires "
                 f"{c['expiry']}, {c['dte']} DTE): bid {c['bid']:.2f} / ask {c['ask']:.2f} / mid {c['mid']:.2f} "
                 f"(spread {c['spr_pct']:.1f}% of mid), delta {c['delta']:+.2f}, IV "
                 + (f"{c['iv'] * 100:.1f}%" if c.get("iv") else "n/a")
                 + f", volume today {c.get('day_vol', 0):,.0f} (prev session {c.get('prev_vol', 0):,.0f})")
        L.append(f"  Break-even at expiry: {_money(p.get('breakeven_expiry'))} ({p.get('breakeven_move_pct', 0):+.2f}% "
                 f"from {_money(a['spot'])}, paying the ask); the bid-ask spread alone is about a "
                 f"{_money(p.get('spread_underlying_move'))} move in the underlying at this delta")
    L.append(f"  {PLAN_LABEL}: underlying stop {_money(p.get('stop'))} ({a['cfg_plan']['stop_atr']:g} ATR against), "
             f"target {_money(p.get('target'))} ({a['cfg_plan']['target_atr']:g} ATR in favour; daily ATR14 {_money(p.get('atr'))}), "
             f"time exit {p.get('time_exit')} ET"
             + (f". Option roughly {_money(p.get('opt_at_stop'))} at the stop, {_money(p.get('opt_at_target'))} at the "
                "target (delta-gamma estimate; ignores IV changes and time decay)" if c else ""))
    return "\n".join(L)


def build_email(alerts: list[dict], day: str, now_et: pd.Timestamp, rule_version: str) -> tuple[str, str, str]:
    names = ", ".join(f"{a['symbol']} {'call' if a['side'] > 0 else 'put'}" for a in alerts)
    subj = f"MCF options watch {now_et:%H:%M} ET: {names} (unvalidated watch alert)"
    body = [DISCLAIMER, "",
            f"Options watch {day} {now_et:%H:%M} ET - rule {rule_version}. A heads-up to look at, not an instruction; "
            "no order was placed. The outcome (max move each way, stop or target first, the contract's 15:30 result "
            "from real option trades) is filled in after the close.", ""]
    body += [alert_text(a) + "\n" for a in alerts]
    body += [DISCLAIMER]
    text = "\n".join(body)
    html = ("<div style='font-family:system-ui,sans-serif;font-size:14px'><p><b>" + DISCLAIMER + "</b></p><pre "
            "style='white-space:pre-wrap;font-family:ui-monospace,monospace;font-size:13px'>"
            + "\n".join(body[2:-1]).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            + "</pre><p><b>" + DISCLAIMER + "</b></p></div>")
    return subj, text, html


def email_gate(cfg: dict | None) -> tuple[bool, str]:
    """(open?, why). The global pause (report.email_enabled: false in config/default.yaml, owner 2026-10-27) holds every
    MCF email; the options watch has its own switch, config/options_watch.json "email_enabled" (owner 2026-12-02: "Turn
    on the options alert emails only"). True opens the gate for the options-watch alert emails and the eod recap only."""
    from ..report import brief

    own = (cfg or {}).get("email_enabled") is True
    if not brief.emails_paused():
        return True, "open (global email pause off)"
    if own:
        return True, ("open for the options watch only (options_watch.json email_enabled: true); the global pause "
                      "report.email_enabled: false still holds every other MCF email")
    return False, "paused (report.email_enabled: false and options_watch.json email_enabled is not true)"


def deliver(subj: str, text: str, html: str | None, dry_run: bool, cfg: dict | None = None) -> str:
    """Send through mcf.report.brief.send_email. The global email pause applies unless the options watch's own switch
    (cfg["email_enabled"]) is true - see email_gate. Returns the status."""
    cfg = load_config() if cfg is None else cfg
    gate_open, why = email_gate(cfg)
    if dry_run:
        smtp = bool(os.environ.get("MCF_SMTP_USER") and os.environ.get("MCF_SMTP_PASSWORD"))
        verdict = ("WOULD SEND" if gate_open and smtp else
                   "would NOT send (SMTP secrets not set)" if gate_open else "would NOT send (paused)")
        print(f"----- DRY RUN: email not sent; email gate {why}; {verdict} -----\nSubject: " + subj + "\n\n" + text
              + "\n-----------------------------------")
        return "dry_run"
    from ..report import brief

    if not gate_open:
        print(f"email paused (report.email_enabled: false): not sent - {subj}")
        return "paused"
    if not (os.environ.get("MCF_SMTP_USER") and os.environ.get("MCF_SMTP_PASSWORD")):
        print(f"SMTP secrets not set: not sent - {subj}")
        return "no_smtp"
    to = os.environ.get("MCF_EMAIL_TO")
    if not to:
        try:
            from ..config import load_config as _lc
            to = _lc().get("report", {}).get("email_to") or ""
        except Exception:      # noqa: BLE001
            to = ""
    try:
        brief.send_email(subj, text, html, to, pause_exempt=True)   # gate checked above (options watch only)
        return "sent"
    except Exception as e:     # noqa: BLE001 - an email must never stop the watch
        print(f"email not sent: {e.__class__.__name__}")
        return f"error:{e.__class__.__name__}"


def print_gate(cfg: dict | None) -> None:
    """One log line per run: is the email gate open, and are the SMTP secrets present (presence only, never values)."""
    gate_open, why = email_gate(cfg)
    smtp = bool(os.environ.get("MCF_SMTP_USER") and os.environ.get("MCF_SMTP_PASSWORD"))
    print(f"options-watch email gate: {why}; SMTP secrets {'present' if smtp else 'missing'}")


# ---------------------------------------------------------------- the scan
class _Ctx:
    """The fields steady_research.features reads (symbol, bars, prev_close, peers)."""

    def __init__(self, symbol, bars, prev_close, peers):
        self.symbol, self.bars, self.prev_close, self.peers = symbol, bars, prev_close, peers


def daily_priors(daily: pd.DataFrame | None, day: str, n: int = 14) -> tuple[float, float]:
    """(previous close, ATR over the last n sessions before `day`) from daily bars."""
    if daily is None or daily.empty:
        return float("nan"), float("nan")
    d = daily[daily.index.date < pd.Timestamp(day).date()]
    if d.empty:
        return float("nan"), float("nan")
    pc = d["close"].shift(1)
    tr = pd.concat([d["high"] - d["low"], (d["high"] - pc).abs(), (d["low"] - pc).abs()], axis=1).max(axis=1)
    return float(d["close"].iloc[-1]), float(tr.tail(n).mean())


def earnings_excluded(cfg: dict, day: date, symbols: list[str], get=None, log=print) -> dict[str, str]:
    """Owner 2026-12-03: no alert on a stock with an earnings report in the next `next_days` trading days, or within
    `after_days` trading days after one (report day = day 0; allowed again on report day + after_days).
    {SYM: why} for blocked names. ETFs have no earnings. If the forward calendar is unavailable every stock is blocked
    (fail closed). Source: mcf.data.earnings (public Nasdaq calendar, Alpaca news fallback)."""
    e = cfg.get("earnings") or {}
    stocks = sorted(set(symbols) - set(cfg.get("etfs", [])) - {SPY})
    if not e.get("enabled", True) or not stocks:
        return {}
    from ..data.earnings import blackout

    nxt, aft = int(e.get("next_days", 5)), int(e.get("after_days", 2))
    d = pd.Timestamp(day)
    lo = (d - pd.offsets.BDay(max(aft - 1, 0))).date()
    hi = (d + pd.offsets.BDay(nxt)).date()
    res = blackout(day, stocks, max(nxt, aft), state_dir=None, get=get, log=log)
    out = {}
    for s, dates in (res.get("symbols") or {}).items():
        hit = sorted(x for x in dates if lo <= date.fromisoformat(x) <= hi)
        if hit:
            out[s] = f"earnings {hit[0]}"
    if not res.get("complete"):
        out.update({s: "earnings calendar unavailable" for s in stocks if s not in out})
    return out


def scan(cfg: dict, now_et: pd.Timestamp, getter=None, chain_fn=None, inplay=None,
         earnings=None) -> tuple[list[dict], list[dict]]:
    """One pass: (fired alerts with a contract, diagnostics for every candidate). No state, no email.
    `earnings`: {SYM: why} to skip (default: earnings_excluded, owner rule 2026-12-03)."""
    from ..strategies.steady_research import SECTOR_ETFS, features

    day = str(now_et.date())
    etfs = set(cfg.get("etfs", [])) | {SPY}
    ip = inplay if inplay is not None else inplay_names(cfg, now_et, getter=getter)
    ip_map = {r["symbol"]: r for r in ip}
    cands = list(dict.fromkeys(list(cfg.get("core", [])) + list(ip_map)))
    syms = sorted(set(cands) | {SPY, *SECTOR_ETFS})
    open_ = now_et.normalize() + pd.Timedelta(hours=9, minutes=30)
    bars = D.stock_bars(syms, open_, now_et, "1Min", getter=getter)
    cut = now_et.floor("min") - pd.Timedelta(minutes=1)          # keep bars that have closed
    bars = {s: b[b.index <= cut] for s, b in bars.items()}
    daily = D.stock_bars(cands, now_et.normalize() - pd.Timedelta(days=40), now_et.normalize(), "1Day", getter=getter)
    peers = {s: bars.get(s) for s in (SPY, *SECTOR_ETFS) if bars.get(s) is not None and len(bars.get(s))}
    sc = cfg.get("signal") or {}
    fired, diag = [], []
    chain_fn = chain_fn or D.chain_snapshot
    if earnings is None:
        try:
            earnings = earnings_excluded(cfg, now_et.date(), cands)
        except Exception as e:      # noqa: BLE001 - fail closed: no stock alerts without a calendar
            print(f"earnings check failed ({e.__class__.__name__}); stocks skipped")
            earnings = {s: "earnings check failed" for s in cands if s not in set(cfg.get("etfs", [])) | {SPY}}
    for s in cands:
        if s in earnings:
            diag.append({"symbol": s, "fail": earnings[s]})
            continue
        b = bars.get(s)
        pc, atr = daily_priors(daily.get(s), day, int((cfg.get("plan") or {}).get("atr_days", 14)))
        row = {"symbol": s}
        if b is None or not len(b) or not (pc == pc and atr == atr and atr > 0):
            diag.append(dict(row, fail="no bars / priors"))
            continue
        last = b.index[-1]
        if (now_et - last).total_seconds() / 60 > float(sc.get("max_bar_age_min", 5)) + 1:
            diag.append(dict(row, fail="stale bars"))
            continue
        g = int((last.hour * 60 + last.minute) - 570) + 1
        f = features(_Ctx(s, b, pc, peers), g)
        if f is None:
            diag.append(dict(row, fail="features unavailable"))
            continue
        is_etf = s in etfs
        sres = score(f, cfg, is_etf)
        row.update(S=round(sres["S"], 3), fail=sres["fail"])
        if not sres["side"]:
            diag.append(row)
            continue
        c = cfg.get("contract") or {}
        try:
            chain = chain_fn(s, f["px"], now_et.date(), max_dte=int(c.get("dte_max", 14)),
                             band=float(c.get("strike_band", 0.08)), opt_type="call" if sres["side"] > 0 else "put",
                             feed=c.get("feed", "opra"), min_dte=0 if c.get("allow_0dte") else 1, getter=getter)
        except Exception as e:      # noqa: BLE001 - one name's chain must not stop the scan
            diag.append(dict(row, fail=f"chain error {e.__class__.__name__}"))
            continue
        con, why = select_contract(chain, sres["side"], cfg, is_etf)
        if con is None:
            diag.append(dict(row, fail=why))
            continue
        con = {k: (v.isoformat() if isinstance(v, date) else (None if isinstance(v, float) and v != v else v))
               for k, v in con.items()}
        a = {"id": f"{day}-{s}", "day": day, "time_et": f"{now_et:%H:%M}", "ts": now_et.isoformat(),
             "decision_bar": str(last), "symbol": s, "side": sres["side"], "spot": round(float(f["px"]), 4),
             "S": round(sres["S"], 4), "inplay": s in ip_map, "is_etf": is_etf,
             "features": {k: (round(float(f[k]), 6) if isinstance(f[k], (int, float, np.floating)) else f[k])
                          for k in ("gap", "ret_o", "rs_spy", "rs_sec", "sector", "vwap", "orb", "z_ret", "z_rs", "sig", "g")},
             "reasons": reasons(f, sres, ip_map.get(s, {}).get("gap_pct") if s in ip_map else f["gap"] * 100),
             "contract": con, "plan": plan(float(f["px"]), atr, sres["side"], con, cfg, day),
             "cfg_plan": {k: (cfg.get("plan") or {}).get(k, d) for k, d in (("stop_atr", 0.5), ("target_atr", 1.0))},
             "rule_version": cfg.get("rule_version", "?")}
        fired.append(a)
        diag.append(dict(row, fail=None, contract=con["symbol"]))
    return fired, diag


def run_watch(state_dir: str | os.PathLike, cfg: dict | None = None, now_et: pd.Timestamp | None = None,
              dry_run: bool = False, force: bool = False, getter=None, chain_fn=None, inplay=None) -> dict:
    cfg = cfg or load_config()
    now_et = now_et or pd.Timestamp.now(tz=NY)
    day = str(now_et.date())
    st = Path(state_dir)
    print_gate(cfg)
    if not force and not in_window(now_et, cfg):
        print(f"{now_et:%F %H:%M} ET: outside the watch window {cfg.get('window_et')} on a market day; nothing to do")
        return {"status": "outside_window"}
    fired, diag = scan(cfg, now_et, getter=getter, chain_fn=chain_fn, inplay=inplay)
    already = alerted_today(st, day)
    n_sent = emails_today(st, day)
    emailed, logged = dedupe_and_cap(fired, already, n_sent, cfg)
    for d in diag:
        print(f"  {d['symbol']:<6} S={d.get('S', '')!s:<7} {d.get('contract') or d.get('fail') or ''}")
    status = None
    if emailed:
        subj, text, html = build_email(emailed, day, now_et, cfg.get("rule_version", "?"))
        status = deliver(subj, text, html, dry_run, cfg)
    out = {"status": "ok", "fired": [a["symbol"] for a in fired], "emailed": [a["symbol"] for a in emailed],
           "logged_only": [a["symbol"] for a in logged], "email_status": status, "emails_before": n_sent}
    print(json.dumps(out))
    if dry_run:
        return out
    for a in emailed:
        a.update(emailed=True, email_status=status, email_n=n_sent + 1)
    for a in logged:
        a.update(emailed=False, email_status="cap" if n_sent >= int((cfg.get("alerts") or {}).get("max_emails_per_day", 3))
                 else "names_per_email_cap", email_n=None)
    _append(st / "alerts" / f"{day}.jsonl", emailed + logged)
    if emailed:
        _append(st / "emails" / f"{day}.jsonl", [{"ts": now_et.isoformat(), "symbols": out["emailed"], "status": status}])
    _append(st / "scans" / f"{day}.jsonl", [{"ts": now_et.isoformat(), "rule_version": cfg.get("rule_version"),
                                              "candidates": diag}])
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m mcf.options", description="Options WATCH alerts (no orders). "
                                 + DISCLAIMER)
    ap.add_argument("command", choices=["watch", "eod"])
    ap.add_argument("--state-dir", default="state")
    ap.add_argument("--config", default=None)
    ap.add_argument("--dry-run", action="store_true", help="print the email instead of sending; write no state")
    ap.add_argument("--force", action="store_true", help="ignore the time window (watch) / the after-16:00 check (eod)")
    ap.add_argument("--day", default=None, help="eod: the day to fill (default today ET)")
    a = ap.parse_args(argv)
    cfg = load_config(a.config)
    if a.command == "watch":
        run_watch(a.state_dir, cfg, dry_run=a.dry_run, force=a.force)
    else:
        from .outcomes import run_eod
        run_eod(a.state_dir, cfg, day=a.day, dry_run=a.dry_run, force=a.force)
    return 0
