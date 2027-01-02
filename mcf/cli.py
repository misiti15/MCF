"""Command line entry point.

  mcf demo                         synthetic-data smoke run -> journal -> dashboard
  mcf download --symbols SPY,QQQ --start 2024-01-01 --end 2025-01-01
  mcf universe                     list tradable symbols (Alpaca assets)
  mcf backtest --start 2024-01-01 [--symbols ...] [--label name]
  mcf dashboard [--out reports/dashboard.html]
  mcf discover                     weekly setup discovery -> reports/discovery (candidates only)
  mcf eod                          end-of-day report email (chart, top-10 losers, CSV)
  mcf prep                         pre-market: universe + priors into the state dir
  mcf live [--dry-run]             one CI job of the live paper session (runs to close or job limit)
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
from datetime import datetime

import pandas as pd

from .analytics.metrics import breakdowns, gate_check, summarize
from .backtest.engine import Backtester
from .config import load_config, load_dotenv
from .data.store import BarStore
from .journal import Journal
from .strategies.setups import build_strategies


def _symbols(arg: str | None, store: BarStore) -> list[str]:
    if arg:
        return [s.strip().upper() for s in arg.split(",") if s.strip()]
    return store.symbols()


def _print_report(trades: pd.DataFrame, cfg: dict | None = None) -> None:
    s = summarize(trades)
    print(json.dumps({k: (round(v, 4) if isinstance(v, float) else v) for k, v in s.items()}, indent=2))
    if cfg and not trades.empty:
        print("\n== promotion gates (per setup) ==")
        for name, g in trades.groupby("strategy"):
            ok, fails = gate_check(summarize(g), cfg.get("gates", {}))
            print(f"  {name:<22} {'PASS' if ok else 'FAIL: ' + '; '.join(fails)}")
    b = breakdowns(trades)
    for name in ("strategy", "time_of_day", "weekday", "exit_reason"):
        if name in b:
            print(f"\n== by {name} ==")
            print(b[name].round(3).to_string())


def cmd_backtest(args, cfg):
    store = BarStore(cfg["data"]["cache_dir"])
    data = store.load_many(_symbols(args.symbols, store), args.start, args.end)
    if not data:
        raise SystemExit("no cached data: run `mcf download` (or import CSVs) first")
    strategies = build_strategies(cfg)
    if args.only:
        keep = set(args.only.split(","))
        strategies = [s for s in strategies if s.name in keep]
    print(f"backtesting {len(data)} symbols with {[s.name for s in strategies]}")
    from .spy_exit import SPY, enabled as spy_exit_on
    spy = None
    if spy_exit_on(strategies) and SPY not in data:      # SPYEXIT: SPY bars as exit context only (never traded)
        spy = store.load_many([SPY], args.start, args.end).get(SPY)
        if spy is None or spy.empty:
            print("SPY bars not cached: spy_exit_pct exits cannot fire in this backtest")
    trades = Backtester(strategies, cfg).run(data, progress=True, spy=spy)
    _print_report(trades, cfg)
    j = Journal(cfg["data"]["journal_path"])
    run = j.new_run("backtest", args.label or f"bt {args.start}..{args.end or 'now'}", cfg)
    j.add_trades(run, trades)
    j.set_summary(run, summarize(trades))
    print(f"\nsaved as run {run}")


def cmd_demo(args, cfg):
    from .data.synthetic import make_universe

    syms = ["SPY", "QQQ", "IWM", "DIA"] + [f"SYN{i:02d}" for i in range(36)]
    data = make_universe(syms, days=args.days)
    cfg["universe"]["min_avg_dollar_volume"] = 0
    cfg["account"]["max_daily_loss_r"] = 1e9  # random data trips the daily stop; lift it so every setup shows
    trades = Backtester(build_strategies(cfg), cfg).run(data)
    _print_report(trades, cfg)
    j = Journal(cfg["data"]["journal_path"])
    run = j.new_run("backtest", "DEMO synthetic data (not real results)", cfg)
    j.add_trades(run, trades)
    from .dashboard.build import build

    print("dashboard:", build(cfg["data"]["journal_path"], args.out))


def cmd_download(args, cfg):
    load_dotenv()
    from .data.alpaca_data import download_to_store

    store = BarStore(cfg["data"]["cache_dir"])
    syms = _symbols(args.symbols, store)
    n = download_to_store(syms, datetime.fromisoformat(args.start), datetime.fromisoformat(args.end), store,
                          feed=args.feed or cfg["data"]["feed"])
    print(f"saved {n} symbols to {store.dir}")


def cmd_universe(args, cfg):
    load_dotenv()
    from .data.universe import build_universe

    df = build_universe(cfg, args.out or "data/universe.csv")
    print(f"{len(df)} symbols ({df.tier.value_counts().to_dict()}); ADV ${df.adv.min() / 1e6:.0f}M..${df.adv.max() / 1e9:.1f}B; "
          f"shortable+ETB {int((df.shortable & df.easy_to_borrow).sum())}")


def cmd_dashboard(args, cfg):
    from .dashboard.build import build

    print("dashboard:", build(cfg["data"]["journal_path"], args.out))


def cmd_brief(args, cfg):
    load_dotenv()
    from .report.brief import build_brief, send_email

    spy = None
    try:   # HK-0102: SPY bars of the day, only for the SPY 09:50->15:55 range beside the target line (read-only GET)
        from datetime import datetime, timedelta

        from .data.bars import normalize, rth
        from .data.priors import _bars, _client

        d0 = datetime.fromisoformat(args.day or str(pd.Timestamp.now(tz="America/New_York").date()))
        df = _bars(_client(), ["SPY"], d0, d0 + timedelta(days=1), 1, cfg["data"]["feed"])
        spy = rth(normalize(df.droplevel(0))) if len(df) else None
    except Exception as e:   # noqa: BLE001 - the brief is built without the range
        print(f"SPY bars unavailable (no SPY range in the brief): {type(e).__name__}")
    subject, text, html_body = build_brief(Journal(cfg["data"]["journal_path"]), args.day, args.kind,
                                           cfg.get("report", {}).get("dashboard_url"), spy_bars=spy)
    print(text)
    if args.send:
        send_email(subject, text, html_body, os.environ.get("MCF_EMAIL_TO") or cfg["report"]["email_to"])
        print("sent")


def _state_cfg(cfg, state_dir):
    cfg["data"]["journal_path"] = os.path.join(state_dir, "journal.db")
    return cfg


def cmd_prep(args, cfg):
    load_dotenv()
    from .execution.session import NY, prep

    day = pd.Timestamp(args.day) if args.day else pd.Timestamp.now(tz=NY)
    prep(cfg, args.state_dir, day.date())


def cmd_live(args, cfg):
    """One CI slot of the live paper session (see mcf/execution/session.py)."""
    load_dotenv()
    from .execution.runner import PaperRunner
    from .execution.session import NY, Publisher, flatten_only, job_deadline, prep

    now = pd.Timestamp.now(tz=NY)
    until = job_deadline(now, cfg.get("live", {}), os.environ.get("MCF_JOB_T0"))   # HK-FLAT-1113: by job limit - 20 min
    if until is None and not args.force:
        print(f"{now:%a %H:%M} ET is outside the trading-job window: nothing to do")
        return
    import json as _json

    slot = f"job {now:%H:%M}"
    _state_cfg(cfg, args.state_dir)
    from .execution.session import freeze_setups

    note = freeze_setups(cfg, args.state_dir, now)
    print(note)
    pub = Publisher(args.state_dir, enabled=not args.no_push)
    priors = prep(cfg, args.state_dir, now.date())
    status = os.path.join(args.state_dir, "status.json")
    last = {"journal": None}

    def on_status(st):
        paths = ["status.json", "adopted"]
        ts = pd.Timestamp.now(tz=NY)
        if last["journal"] is None or ts - last["journal"] >= pd.Timedelta(minutes=2) or st["phase"] in ("closed", "handover"):
            paths.append("journal.db")
            last["journal"] = ts
        try:   # intraday attribution: total P/L (closed + open) by setup every status, for the EOD chart
            by: dict[str, float] = {}
            for p in st.get("positions") or []:
                if p["strategy"] == PaperRunner.ADOPTED:   # HK-FLAT-1113: adopted lots are no setup's P/L
                    continue
                by[p["strategy"]] = by.get(p["strategy"], 0.0) + float(p.get("upl") or 0)
            for c in st.get("closed") or []:
                by[c["strategy"]] = by.get(c["strategy"], 0.0) + float(c.get("pnl") or 0)
            ip = Path(args.state_dir) / "intraday" / f"{now.date()}.jsonl"
            ip.parent.mkdir(parents=True, exist_ok=True)
            with ip.open("a") as f:
                f.write(_json.dumps({"t": st["asof_et"][11:16], "by_setup": {k: round(v, 2) for k, v in by.items()},
                                     "total": round(sum(by.values()), 2)}) + "\n")
            paths.append("intraday")
        except Exception as e:
            print(f"intraday log failed: {e}")
        if runner.poll_log_dir:
            paths.append("polls")   # live.log_poll_inputs: new gzip chunks only (each chunk is written once)
        if runner.quote_log_dir:
            paths.append("quotes")  # recorded decision quotes (owner 2026-11-17): new gzip chunks only
        pub.push(paths, f"status {st['asof_et']} ({st['phase']})")

    eb = None
    if cfg.get("universe", {}).get("earnings_blackout_days"):
        from .data.earnings import blackout

        eb = blackout(now.date(), sorted(priors), int(cfg["universe"]["earnings_blackout_days"]), args.state_dir)
        priors = {s: p for s, p in priors.items() if s not in eb["symbols"]}
    print(f"{slot}: {len(priors)} symbols, until {until or 'close'}, dry_run={args.dry_run}")
    runner = PaperRunner(cfg, build_strategies(cfg), priors, dry_run=args.dry_run, status_path=status,
                         on_status=on_status)
    if runner.shadow is not None:   # BASE1 baseline twin (owner C3-EPOCH 2026-11-18): Primary only, journal-only shadow
        try:
            from .execution.shadow import baseline_strategies

            nb = runner.shadow.add_extras(baseline_strategies(cfg), baseline=True)
            if nb:
                print(f"{slot}: baseline {(cfg.get('baseline') or {}).get('id', 'BASE1')} shadow twin on ({nb} setups, no orders)")
        except Exception as e:     # never fatal: live trades exactly as before without it
            print(f"baseline shadow off: {type(e).__name__}: {e}")
    if cfg.get("live", {}).get("log_poll_inputs", True):
        runner.poll_log_dir = os.path.join(args.state_dir, "polls")
    if cfg.get("live", {}).get("log_quotes", True):
        runner.quote_log_dir = os.path.join(args.state_dir, "quotes")
    runner.flatten_only = flatten_only(now)   # HK-FLAT-1113b: 15:50-16:05 ET start: no entries, closing flatten only
    if runner.flatten_only:
        print(f"{slot}: started {now:%H:%M} ET (15:50 or later): no new entries, closing flatten only")
    runner.kill_git_dir = args.state_dir   # LR4: the kill flag (mcf-control branch) is read through this checkout
    if eb is not None:
        runner.health.update(earnings_excluded=len(eb["symbols"]), earnings_source=eb["source"],
                             earnings_complete=eb["complete"])
    runner.run(until=until)
    paths = ["status.json", "journal.db", "universe.csv", "setups", "earnings", "earnings_cal", "polls", "quotes", "adopted"]
    end = pd.Timestamp.now(tz=NY)
    if runner.session_done or end.time() >= pd.Timestamp(cfg["session"]["flatten_by"]).time():   # LR1: half days
        from .report.daily_review import write_review

        md = write_review(runner.journal, runner.run_id, str(end.date()), os.path.join(args.state_dir, "reviews"),
                          runner.health)
        print(md.read_text())
        paths.append("reviews")
    pub.push(paths, f"{slot} done {now.date()}")


def cmd_discover(args, cfg):
    load_dotenv()
    from .data.universe import load_universe
    from .discovery import run_discovery

    if args.max_symbols:
        cfg.setdefault("discovery", {})["max_symbols"] = args.max_symbols
    uni = load_universe(args.universe)
    p = run_discovery(cfg, uni, args.out)
    print(f"tried {p['rules_tried']:,} rules; {p['passed_train']} passed training; {p['replicated']} replicated -> {args.out}")


def eod_book(j, rid, day, cfg, broker=None) -> int:
    """EOD booking pass (Gen 2026-11-05): pair every filled order the trade jobs left open in the journal (a job that
    ended early, a replacement job started mid-day, a truncated order list) into trades, with the account's own keys
    (ALPACA_TRADE_*; Primary: ALPACA_*). Read-only at the broker. Returns the number of trades booked."""
    from .execution.reconcile import reconcile_day

    try:
        if j.open_orders(rid).empty:
            return 0
        if broker is None:
            from .execution.alpaca_broker import AlpacaBroker

            broker = AlpacaBroker(paper=True)
        tr = reconcile_day(broker, j, rid, day, cfg)
        j.add_trades(rid, tr)
    except Exception as e:
        print(f"EOD booking skipped: {type(e).__name__}: {e}")
        return 0
    if len(tr):
        print(f"EOD booking: {len(tr)} filled lots the trade jobs had not booked "
              f"(${tr['pnl'].sum():+.2f}; dates {', '.join(sorted(set(tr['date'].astype(str))))})")
    return len(tr)


def cmd_eod(args, cfg):
    """End-of-day report from the saved journal: chart, best 3 / worst 5 trades with charts, CSV; emailed if SMTP secrets exist."""
    load_dotenv()
    import json as _json
    from datetime import datetime, timedelta

    from .data.priors import _bars, _client
    from .data.bars import normalize, rth
    from .report import eod

    day = args.day or str(pd.Timestamp.now(tz="America/New_York").date())
    _state_cfg(cfg, args.state_dir)
    j = Journal(cfg["data"]["journal_path"])
    rid = j.get_or_create_run("paper", "MCF Update (live paper)")
    if not getattr(args, "no_book", False):
        eod_book(j, rid, day, cfg)
    spy = None
    try:
        d0 = datetime.fromisoformat(day)
        df = _bars(_client(), ["SPY"], d0, d0 + timedelta(days=1), 1, cfg["data"]["feed"])
        spy = rth(normalize(df.droplevel(0))) if len(df) else None
    except Exception as e:
        print(f"SPY bars unavailable: {e}")
    rv = Path(args.state_dir) / "reviews" / f"{day}.json"
    review = _json.loads(rv.read_text()) if rv.exists() else None
    ip = Path(args.state_dir) / "intraday" / f"{day}.jsonl"
    intraday = [_json.loads(l) for l in ip.read_text().splitlines() if l.strip()] if ip.exists() else []
    bars, ext = {}, {}
    try:   # 1-minute bars of the day's traded symbols, for best/worst excursion (MFE/MAE) per trade
        _t = j.trades(run_id=rid)
        syms = sorted(set(_t.loc[_t["date"].astype(str) == day, "symbol"])) if len(_t) else []
        if syms:
            d0 = datetime.fromisoformat(day)
            raw = _bars(_client(), syms, d0, d0 + timedelta(days=1), 1, cfg["data"]["feed"])
            ext = {s: normalize(g.droplevel(0)) for s, g in raw.groupby(level=0)}   # incl. pre-market, for trade charts
            bars = {s: rth(v) for s, v in ext.items()}
    except Exception as e:
        print(f"trade bars unavailable: {e}")
    playing = None
    try:   # playing time per setup (owner 2026-10-12): signals, entries, skips, losses to other setups
        from .report import playing_time

        playing = playing_time.from_journal(j, rid, day, cfg, args.state_dir)
    except Exception as e:
        print(f"playing time unavailable: {e}")
    from .report import scorecard

    spy_hist = spy   # BETA1 "Avg R ex-market": SPY 1-minute bars over every session in the journal (one SPY request)
    try:
        _all = j.trades(run_id=rid)
        if len(_all):
            d0 = datetime.fromisoformat(str(min(_all["date"].astype(str))))
            df = _bars(_client(), ["SPY"], d0, datetime.fromisoformat(day) + timedelta(days=1), 1, cfg["data"]["feed"])
            spy_hist = rth(normalize(df.droplevel(0))) if len(df) else spy
    except Exception as e:
        print(f"SPY history unavailable (Avg R ex-market blank): {e}")
    from .costs import with_cost_r

    # LR2 (owner 2026-11-11): every R on the scorecard / leaderboard is R after costs (pnl_adj / risk); raw in r_raw
    card = scorecard.build(with_cost_r(j.trades(run_id=rid)), cfg.get("report", {}).get("scorecard_sessions", 4), playing_time=playing,
                           cfg=cfg, account=cfg.get("account_name", "primary"), whatif=j.trades(kind="whatif"), spy=spy_hist)
    exmkt = {r["setup"]: r for r in card.get("leaderboard", []) if r.get("mkt_n")}
    rep = eod.build(j, rid, day, spy, review, intraday=intraday, bars=bars, playing=playing,
                    chart_bars=ext, exmkt=exmkt, spy_hist=spy_hist)
    eod.save(rep, Path(args.state_dir) / "reports", day)
    scorecard.save(card, args.state_dir)
    try:   # shadow mode (owner 2026-11-16): per-setup shadow scorecard + this account's trust check, for the leaderboard
        from .report import shadow_card

        sc_path = shadow_card.save(shadow_card.build(j, cfg.get("account_name", "primary")), args.state_dir)
        print(f"shadow scorecard: {sc_path}")
    except Exception as e:
        print(f"shadow scorecard unavailable: {type(e).__name__}: {e}")
    print(rep["subject"])
    try:   # owner 2026-11-05: dollar P/L lines up with Alpaca - Alpaca equity change vs journal vs status.json
        from .report import reconcile_pl

        print(reconcile_pl.save([reconcile_pl.reconcile(day, cfg.get("account_name", "primary"), state_dir=args.state_dir)],
                                args.state_dir, day))
    except Exception as e:
        print(f"P/L reconcile unavailable: {type(e).__name__}: {e}")
    if not args.no_send:
        eod.send(rep, os.environ.get("MCF_EMAIL_TO") or cfg["report"]["email_to"], day)


def main(argv=None):
    p = argparse.ArgumentParser(prog="mcf")
    p.add_argument("--config", help="extra YAML merged over config/default.yaml")
    sub = p.add_subparsers(dest="cmd", required=True)

    b = sub.add_parser("backtest")
    b.add_argument("--start", required=True)
    b.add_argument("--end")
    b.add_argument("--symbols")
    b.add_argument("--only", help="comma-separated strategy names")
    b.add_argument("--label")
    b.set_defaults(fn=cmd_backtest)

    d = sub.add_parser("demo")
    d.add_argument("--days", type=int, default=80)
    d.add_argument("--out", default="reports/dashboard.html")
    d.set_defaults(fn=cmd_demo)

    dl = sub.add_parser("download")
    dl.add_argument("--symbols", required=True)
    dl.add_argument("--start", required=True)
    dl.add_argument("--end", required=True)
    dl.add_argument("--feed", choices=["iex", "sip", "delayed_sip"])
    dl.set_defaults(fn=cmd_download)

    u = sub.add_parser("universe")
    u.add_argument("--out")
    u.set_defaults(fn=cmd_universe)

    db = sub.add_parser("dashboard")
    db.add_argument("--out", default="reports/dashboard.html")
    db.set_defaults(fn=cmd_dashboard)

    br = sub.add_parser("brief", help="daily brief (prints; --send emails it)")
    br.add_argument("--day")
    br.add_argument("--kind", default="paper", choices=["paper", "backtest", "live", "reference"])
    br.add_argument("--send", action="store_true")
    br.set_defaults(fn=cmd_brief)

    pr = sub.add_parser("prep", help="pre-market: build universe + priors into the state dir")
    pr.add_argument("--state-dir", default="state")
    pr.add_argument("--day")
    pr.set_defaults(fn=cmd_prep)

    dc = sub.add_parser("discover", help="weekly layered-rule mining (candidates only, never auto-traded)")
    dc.add_argument("--universe", default="data/universe.csv")
    dc.add_argument("--out", default="reports/discovery")
    dc.add_argument("--max-symbols", type=int)
    dc.set_defaults(fn=cmd_discover)

    eo = sub.add_parser("eod", help="end-of-day report (chart, best/worst trades with charts, CSV), emailed if SMTP secrets set")
    eo.add_argument("--state-dir", default="state")
    eo.add_argument("--day")
    eo.add_argument("--no-send", action="store_true")
    eo.add_argument("--no-book", action="store_true", help="skip the EOD booking pass (pairs fills left open in the journal)")
    eo.set_defaults(fn=cmd_eod)

    lv = sub.add_parser("live", help="run one slot of the live paper session")
    lv.add_argument("--state-dir", default="state")
    lv.add_argument("--force", action="store_true", help="run even outside the job window")
    lv.add_argument("--dry-run", action="store_true", help="scan and journal signals, place no orders")
    lv.add_argument("--no-push", action="store_true")
    lv.set_defaults(fn=cmd_live)

    args = p.parse_args(argv)
    args.fn(args, load_config(args.config))


if __name__ == "__main__":
    main()
