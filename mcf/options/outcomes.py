"""End-of-day outcome filler for the options watch (run after 16:00 ET): what happened after each alert.

Per alert of the day (alerts/<day>.jsonl):
  * underlying: max favourable / max adverse move after the alert (to the close and to the plan's time exit; % and ATR),
    whether the suggested plan's stop or target hit first (1-minute highs / lows; both inside one minute = the stop,
    the conservative reading), the plan result in R (R = the stop distance) and the price at the time exit;
  * the contract: its price path from option 1-minute bars (real trades only; minutes without a trade have no bar):
    first trade after the alert, high / low, last trade at or before the time exit (15:30), the result vs the alert's
    ask, and the same after half the alert's bid-ask spread on the way out; the option price when the plan's stop /
    target hit.
Writes outcomes/<day>.jsonl (rewritten: idempotent) and outcomes.csv (every day), and a one-email recap on days with
alerts (alerts.recap_email; sent under the options watch's own email switch, see watch.email_gate). Market data GETs only. Unvalidated research watch alert -
not a trade signal. Educational only - not financial advice."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

import pandas as pd

from . import data as D
from .watch import DISCLAIMER, NY, _jsonl, deliver, print_gate, time_exit


def _after(bars: pd.DataFrame | None, ts: pd.Timestamp) -> pd.DataFrame:
    if bars is None or bars.empty:
        return pd.DataFrame(columns=["open", "high", "low", "close", "volume"],
                            index=pd.DatetimeIndex([], tz=NY), dtype=float)
    return bars[bars.index >= ts.floor("min")]


def underlying_outcome(alert: dict, bars: pd.DataFrame | None, texit: pd.Timestamp) -> dict:
    side, entry = int(alert["side"]), float(alert["spot"])
    p = alert.get("plan") or {}
    stop, target, atr = float(p["stop"]), float(p["target"]), float(p["atr"])
    ts = pd.Timestamp(alert["ts"]).tz_convert(NY)
    aft = _after(bars, ts)
    if aft.empty:
        return {"u_status": "no bars after the alert"}
    win = aft[aft.index < texit]

    def fav_adv(b):
        if b.empty:
            return float("nan"), float("nan")
        fav = (b["high"] - entry) if side > 0 else (entry - b["low"])
        adv = (entry - b["low"]) if side > 0 else (b["high"] - entry)
        return float(fav.max()), float(adv.max())

    out = {"u_status": "ok"}
    for tag, b in (("close", aft), ("exit", win)):
        f, a = fav_adv(b)
        out[f"mfe_pct_{tag}"] = round(f / entry * 100, 3)
        out[f"mae_pct_{tag}"] = round(a / entry * 100, 3)
        out[f"mfe_atr_{tag}"] = round(f / atr, 3)
        out[f"mae_atr_{tag}"] = round(a / atr, 3)
    first, hit_t, exit_px = "time_exit", None, None
    for t, r in win.iterrows():
        s_hit = r["low"] <= stop if side > 0 else r["high"] >= stop
        t_hit = r["high"] >= target if side > 0 else r["low"] <= target
        if s_hit or t_hit:
            first = "stop" if s_hit else "target"
            if s_hit and t_hit:
                first = "stop (same minute as target)"
            hit_t, exit_px = t, (stop if s_hit else target)
            break
    at_exit = float(win["close"].iloc[-1]) if not win.empty else float("nan")
    if exit_px is None:
        exit_px = at_exit
    r_unit = abs(entry - stop)
    out.update(first_hit=first, first_hit_time=hit_t.strftime("%H:%M") if hit_t is not None else None,
               u_at_time_exit=round(at_exit, 4), u_move_pct_at_time_exit=round(side * (at_exit / entry - 1) * 100, 3),
               plan_exit_px=round(float(exit_px), 4),
               plan_r=round(side * (float(exit_px) - entry) / r_unit, 3) if r_unit else None)
    return out


def option_outcome(alert: dict, obars: pd.DataFrame | None, texit: pd.Timestamp, hit_time: str | None) -> dict:
    c = alert.get("contract") or {}
    if not c:
        return {"o_status": "no contract"}
    ask, bid = float(c["ask"]), float(c["bid"])
    half = (ask - bid) / 2
    ts = pd.Timestamp(alert["ts"]).tz_convert(NY)
    aft = _after(obars, ts)
    win = aft[aft.index < texit]
    if win.empty:
        return {"o_status": "no option trades between the alert and the time exit"}
    last = float(win["close"].iloc[-1])
    out = {"o_status": "ok", "o_first_trade": round(float(win["open"].iloc[0]), 4),
           "o_first_trade_time": win.index[0].strftime("%H:%M"), "o_high": round(float(win["high"].max()), 4),
           "o_low": round(float(win["low"].min()), 4), "o_trades_bars": int(len(win)),
           "o_last_at_exit": round(last, 4), "o_last_trade_time": win.index[-1].strftime("%H:%M"),
           "o_ret_vs_ask_pct": round((last / ask - 1) * 100, 2),
           "o_ret_after_spread_pct": round(((last - half) / ask - 1) * 100, 2),
           "o_max_ret_vs_ask_pct": round((float(win["high"].max()) / ask - 1) * 100, 2),
           "o_min_ret_vs_ask_pct": round((float(win["low"].min()) / ask - 1) * 100, 2)}
    q = win["close"].resample("15min", label="right", closed="left").last().dropna()
    out["o_path_15m"] = {t.strftime("%H:%M"): round(float(v), 4) for t, v in q.items()}
    if hit_time:
        h = pd.Timestamp(f"{ts.date()} {hit_time}").tz_localize(NY)
        upto = win[win.index <= h]
        if not upto.empty:
            px = float(upto["close"].iloc[-1])
            out.update(o_at_plan_exit=round(px, 4), o_plan_ret_vs_ask_pct=round((px / ask - 1) * 100, 2))
    return out


def fill_day(alerts: list[dict], cfg: dict, day: str, getter=None) -> list[dict]:
    if not alerts:
        return []
    texit = pd.Timestamp(f"{day} {time_exit(day, cfg).strftime('%H:%M')}").tz_localize(NY)
    open_, close = pd.Timestamp(f"{day} 09:30").tz_localize(NY), pd.Timestamp(f"{day} 16:00").tz_localize(NY)
    ub = D.stock_bars({a["symbol"] for a in alerts}, open_, close, "1Min", getter=getter)
    cons = {a["contract"]["symbol"] for a in alerts if a.get("contract")}
    ob = D.option_bars(cons, open_, close, "1Min", getter=getter) if cons else {}
    out = []
    for a in alerts:
        u = underlying_outcome(a, ub.get(a["symbol"]), texit)
        o = option_outcome(a, ob.get((a.get("contract") or {}).get("symbol")), texit, u.get("first_hit_time"))
        out.append({"id": a["id"], "day": day, "time_et": a["time_et"], "symbol": a["symbol"], "side": a["side"],
                    "spot": a["spot"], "S": a.get("S"), "emailed": a.get("emailed"),
                    "contract": (a.get("contract") or {}).get("symbol"), "c_ask": (a.get("contract") or {}).get("ask"),
                    "c_bid": (a.get("contract") or {}).get("bid"), "c_delta": (a.get("contract") or {}).get("delta"),
                    "stop": a["plan"]["stop"], "target": a["plan"]["target"], "time_exit": time_exit(day, cfg).strftime("%H:%M"),
                    "rule_version": a.get("rule_version"), "filled_at": datetime.now().astimezone().isoformat(), **u, **o})
    return out


def recap_lines(rows: list[dict]) -> list[str]:
    L = []
    for r in rows:
        side = "call" if r["side"] > 0 else "put"
        s = f"{r['symbol']} {side} @ {r['time_et']}: "
        if r.get("u_status") == "ok":
            s += (f"underlying best {r['mfe_pct_exit']:+.2f}% / worst -{r['mae_pct_exit']:.2f}% to the time exit, "
                  f"{r['first_hit']} first" + (f" at {r['first_hit_time']}" if r.get("first_hit_time") else "")
                  + f", plan {r['plan_r']:+.2f}R")
        else:
            s += r.get("u_status", "")
        if r.get("o_status") == "ok":
            s += (f"; contract {r['contract']} {r['c_ask']:.2f} ask -> {r['o_last_at_exit']:.2f} last trade "
                  f"{r['o_last_trade_time']} ({r['o_ret_vs_ask_pct']:+.1f}%, {r['o_ret_after_spread_pct']:+.1f}% after "
                  "half the spread)")
        else:
            s += "; " + str(r.get("o_status"))
        L.append(s)
    return L


def write_csv(state_dir: Path) -> Path:
    rows = []
    for f in sorted((state_dir / "outcomes").glob("*.jsonl")):
        rows += _jsonl(f)
    p = state_dir / "outcomes.csv"
    df = pd.DataFrame(rows)
    if "o_path_15m" in df:
        df["o_path_15m"] = df["o_path_15m"].map(lambda x: json.dumps(x) if isinstance(x, dict) else x)
    df.to_csv(p, index=False)
    return p


def run_eod(state_dir, cfg: dict, day: str | None = None, dry_run: bool = False, force: bool = False,
            getter=None, now_et: pd.Timestamp | None = None) -> list[dict]:
    st = Path(state_dir)
    print_gate(cfg)
    now_et = now_et or pd.Timestamp.now(tz=NY)
    day = day or str(now_et.date())
    if not force and day == str(now_et.date()) and now_et.hour < 16:
        print(f"{now_et:%H:%M} ET: outcomes are filled after 16:00 ET; nothing to do")
        return []
    alerts = _jsonl(st / "alerts" / f"{day}.jsonl")
    if not alerts:
        print(f"no options-watch alerts on {day}")
        return []
    rows = fill_day(alerts, cfg, day, getter=getter)
    lines = recap_lines(rows)
    print(f"Options watch outcomes {day} ({len(rows)} alerts):\n  " + "\n  ".join(lines))
    if dry_run:
        return rows
    (st / "outcomes").mkdir(parents=True, exist_ok=True)
    (st / "outcomes" / f"{day}.jsonl").write_text("".join(json.dumps(r, default=str, sort_keys=True) + "\n" for r in rows))
    write_csv(st)
    marker = st / "emails" / f"{day}.recap"
    if (cfg.get("alerts") or {}).get("recap_email", True) and not marker.exists():
        subj = f"MCF options watch recap {day}: {len(rows)} alert{'s' if len(rows) != 1 else ''} (unvalidated)"
        text = "\n".join([DISCLAIMER, "", f"What happened after today's options-watch alerts (rule "
                          f"{rows[0].get('rule_version')}; underlying from 1-minute bars, contract from real option "
                          "trades, results vs the alert's ask):", ""] + ["- " + l for l in lines] + ["", DISCLAIMER])
        status = deliver(subj, text, None, False, cfg)
        marker.parent.mkdir(parents=True, exist_ok=True)
        marker.write_text(status + "\n")
    return rows
