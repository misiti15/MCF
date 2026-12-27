"""Weekly Session replay refresh (owner 2026-12-17: "refresh and recheck every setup that we currently have on the
leaderboard ... on a weekly basis ... incorporate any new setups"). Reporting only: no setup / exit / risk / config change,
no orders (the replay's broker is simulated), market data read-only, keys only from the environment.

What it does, in order (research/replay_weekly/RUN.md has the exact steps):
  1. setups   = the leaderboard's own list: docs/live/assignments.json `accounts` (every enabled setup per account; the
                Graveyard only with --graveyard). New setups and new accounts are picked up automatically.
  2. sessions = every session from --start (default 2026-11-17, the first session after the last calibration) to the
                latest COMPLETED session with a full session pack. A pack fetched before 16:05 ET (13:05 on a half day) is
                partial (it holds only the morning) and is left out, with its name in the coverage block.
  3. replay   = `python -m mcf.replay run --as-live --universe live --live-cal research/replay_cal/params_v2.json` per
                account: each account's setups exactly as it traded that session (its frozen setups snapshot and its
                account limits then), the full live universe, the live poll schedule, recorded quotes where the account
                logged them, production fills. Per-session outputs are cached, so a weekly run only adds new sessions.
  4. export   = docs/live/replay.json in the dashboard's schema (setups[id] = trades, sessions, win_rate, avg_r, t,
                total_r, date, plus wo_best = avg R w/o best day); R per trade after LR8 costs on the replay's own fills
                (research/replay_cal/score.py `lots`, the same R the calibration uses). Every listed setup gets an entry
                (0 trades when it was replayed and never fired) and a `meta` row (accounts, window, replay vs live on the
                same sessions: live trades, matched %). `coverage` lists what was and was not replayed.
  5. recheck  = research/replay_cal/score.py on the window (all replayed accounts, pooled) ->
                research/replay_cal/weekly/<last session>/ (match, extra, R bias, optimism; targets unchanged).
  6. prints a 5-line summary (for the Saturday scheduled task).

Source name: "Session replay" (docs/GLOSSARY.md). Weight stays as config/effective_sessions.json says (0 below the 95%
tier); this script never edits that file. Never reads the locked block 2024-11-01..2025-02-28 (store.check_dates).
Educational only - not financial advice."""

from __future__ import annotations

import argparse
import json
import os
import sqlite3
import subprocess
import sys
import tempfile
from datetime import date, datetime, timedelta
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "research" / "replay_cal"))
from mcf.analytics.robust import wo_top_days  # noqa: E402
from mcf.replay import store  # noqa: E402
from mcf.replay.export import setup_stats  # noqa: E402

NY = "America/New_York"
PARAMS = "research/replay_cal/params_v2.json"
START = "2026-11-17"
ENGINE = ("Session replay (mcf/replay, calibrated: livecal params_v2, as traded per account, full live universe, "
          "LR8 costs on replay fills)")
DISCLAIMER = "Educational only - not financial advice."


def log(*a):
    print(*a, file=sys.stderr, flush=True)


# ------------------------------------------------------------------------------------------------ 1. setups / accounts
def leaderboard(root: Path = ROOT, graveyard: bool = False) -> dict[str, list[str]]:
    """account -> enabled setups, from docs/live/assignments.json (the leaderboard's live list)."""
    asg = json.loads((root / "docs" / "live" / "assignments.json").read_text())
    return {a: list(v) for a, v in (asg.get("accounts") or {}).items() if graveyard or a != "graveyard"}


# ------------------------------------------------------------------------------------------------------- 2. sessions
def pack_complete(d: date) -> tuple[bool, str]:
    """(True, '') when the session's 1min pack was fetched after that session closed; else (False, why)."""
    p = store.pack_path(d)
    if not p.exists():
        return False, "no session pack"
    m = store.pack_meta(p)
    fa = m.get("fetched_at")
    if not fa:
        return True, ""
    t = pd.Timestamp(fa)
    t = t.tz_convert(NY) if t.tzinfo else t.tz_localize(NY)
    from mcf.execution.market_calendar import close_minutes

    close = pd.Timestamp(str(d), tz=NY) + timedelta(minutes=close_minutes(d, use_http=False) + 5)   # 13:05 half day
    if t < close:
        return False, f"partial pack (fetched {t:%Y-%m-%d %H:%M} ET, before the close)"
    return True, ""


def sessions(start: str, end: str | None = None) -> tuple[list[date], dict[str, str]]:
    """Sessions in [start, end] with a complete pack (end default: the latest completed session), and the skipped ones."""
    now = pd.Timestamp.now(tz=NY)
    hi = pd.Timestamp(end).date() if end else (now.date() if now.hour >= 18 else now.date() - timedelta(days=1))
    days = [d for d in store.sessions(start, hi)]
    store.pull_packs(days, log=log)
    out, skipped = [], {}
    for d in days:
        if not store.pack_path(d).exists():
            if store.frozen_setups(d, "origin/mcf-data") is not None:     # live traded that day: the pack is missing
                skipped[str(d)] = "no session pack published (store-bars)"
            continue                                   # else a holiday / no session
        ok, why = pack_complete(d)
        if ok:
            out.append(d)
        else:
            skipped[str(d)] = why
    return out, skipped


def deepen(start: str, base: str = "claude/intraday-trading-system-witis4") -> None:
    """The as-traded replay reads each session's account limits / risk switches from the config committed before that
    session (harness.config_at): a shallow clone must reach back past `start` (it fails loudly otherwise)."""
    r = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--is-shallow-repository"], capture_output=True, text=True)
    if r.stdout.strip() != "true":
        return
    since = (pd.Timestamp(start) - pd.Timedelta(days=21)).date()
    subprocess.run(["git", "-C", str(ROOT), "fetch", "-q", f"--shallow-since={since}", "origin", base], check=False)


# ------------------------------------------------------------------------------------------------------- 3. replay
def done(runs: Path, acct: str, d: date) -> bool:
    return (runs / acct / str(d) / "stats.json").exists()


def replay(runs: Path, accounts: list[str], days: list[date], jobs: int) -> list[str]:
    """Run the replay for every (account, session) pair not done yet, one runner process per pair (`jobs` at a time,
    newest session first): a process that dies (e.g. out of memory) loses only its own pair, which is retried on the
    next run. Returns the pairs sent to the runner."""
    from concurrent.futures import ThreadPoolExecutor

    todo = [(a, d) for d in sorted(days, reverse=True) for a in accounts if not done(runs, a, d)]
    if not todo:
        log("replay: every session already replayed")
        return []
    env = {**os.environ, "PYTHONPATH": str(ROOT) + os.pathsep + os.environ.get("PYTHONPATH", "")}
    log(f"replay: {len(todo)} account-sessions to run, {jobs} at a time")

    def one(pair):
        a, d = pair
        cmd = [sys.executable, "-m", "mcf.replay", "run", "--account", a, "--as-live", "--dates", str(d),
               "--universe", "live", "--fills", "costs", "--live-cal", PARAMS, "--jobs", "1",
               "--label", "weekly-aslive", "--out", str(runs)]
        r = subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True, text=True)
        ok = done(runs, a, d)
        log(f"replay: {a} {d} {'ok' if ok else 'FAILED (exit ' + str(r.returncode) + ')'}")
        return f"{a} {d}"

    with ThreadPoolExecutor(max_workers=max(1, jobs)) as ex:
        return list(ex.map(one, todo))


# ------------------------------------------------------------------------------------------------------- 4. export
def replay_lots(runs: Path, acct: str, days: list[str]) -> tuple[pd.DataFrame, dict, list]:
    """LR8 lots of one account over the sessions, the setups enabled per session, and errors."""
    from score import lots  # research/replay_cal/score.py

    parts, enabled, errors = [], {}, []
    for d in days:
        p = runs / acct / d
        st = p / "stats.json"
        if not st.exists():
            ej = p / "error.json"
            errors.append(f"{acct} {d}: " + (json.loads(ej.read_text()).get("error", "error") if ej.exists()
                                              else "not replayed"))
            continue
        s = json.loads(st.read_text())
        if s.get("error"):
            errors.append(f"{acct} {d}: {s['error']}")
            continue
        enabled[d] = list(s.get("setups") or [])
        f = p / "trades.csv.gz"
        if f.exists():
            t = pd.read_csv(f)
            t = t[t["broker_order_id"].notna()] if len(t) else t
            if len(t):
                t["date"] = d
                parts.append(lots(t).assign(account=acct))
    L = pd.concat(parts, ignore_index=True) if parts else pd.DataFrame(columns=["setup", "day", "r", "account"])
    return L, enabled, errors


def live_lots(branch_dbs: dict[str, Path], acct: str, days: list[str]) -> pd.DataFrame:
    from score import load_live, lots

    db = branch_dbs.get(acct)
    if db is None or not db.exists():
        return pd.DataFrame(columns=["setup", "symbol", "side", "day", "min", "r"])
    _, lt = load_live(db, days)
    return lots(lt).assign(account=acct)


def journals(accounts: list[str], out: Path) -> dict[str, Path]:
    """Each account's live journal.db from its data branch (read-only git show) -> out/<branch>.db."""
    from score import BRANCH_DB

    out.mkdir(parents=True, exist_ok=True)
    res = {}
    for a in accounts:
        br = BRANCH_DB.get(a, f"mcf-data-{a}")
        r = subprocess.run(["git", "-C", str(ROOT), "show", f"origin/{br}:journal.db"], capture_output=True)
        if r.returncode or not r.stdout:
            log(f"journals: {br} has no journal.db")
            continue
        p = out / f"{br}.db"
        p.write_bytes(r.stdout)
        res[a] = p
    return res


def stats_of(x: pd.DataFrame) -> dict:
    st = setup_stats(x.rename(columns={"r": "r_multiple", "day": "session"}))
    days = {d: [len(g), float(g["r"].sum())] for d, g in x.groupby("day")} if len(x) else {}
    wo = wo_top_days(days, 1)
    st["wo_best"] = None if wo is None else round(float(wo), 3)
    st["date"] = str(x["day"].max()) if len(x) else None
    return st


def build(runs: Path, board: dict[str, list[str]], days: list[str], skipped: dict, dbs: dict[str, Path]) -> dict:
    from score import match

    allr, alll, enabled_by, errors = [], [], {}, []
    for acct in board:
        R, en, err = replay_lots(runs, acct, days)
        errors += err
        have = sorted(en)
        Lv = live_lots(dbs, acct, have)
        if len(R) and len(Lv):     # replay vs live on the same sessions (decision bar, research/replay_cal method)
            pairs = match(Lv.reset_index(drop=True), R.reset_index(drop=True), 0)
            mi = {i for i, _ in pairs}
            Lv = Lv.reset_index(drop=True)
            Lv["m"] = [i in mi for i in range(len(Lv))]
        else:
            Lv["m"] = False
        allr.append(R)
        alll.append(Lv)
        for d, names in en.items():
            for n in names:
                enabled_by.setdefault(n, {}).setdefault(acct, []).append(d)
    allr, alll = [x for x in allr if len(x)], [x for x in alll if len(x)]
    R = pd.concat(allr, ignore_index=True) if allr else pd.DataFrame(columns=["setup", "day", "r", "account"])
    Lv = pd.concat(alll, ignore_index=True) if alll else pd.DataFrame(columns=["setup", "day", "r", "account", "m"])
    listed = sorted({n for v in board.values() for n in v})
    setups, meta = {}, {}
    for n in sorted(set(listed) | set(R["setup"])):
        x = R[R["setup"] == n]
        en = enabled_by.get(n, {})
        if not len(x) and not en:
            continue                                  # listed, but never enabled in a replayed session (new)
        st = stats_of(x)
        setups[n] = {k: st.get(k) for k in ("trades", "sessions", "win_rate", "avg_r", "t", "total_r", "date",
                                             "wo_best")}
        lv = Lv[Lv["setup"] == n]
        en_days = sorted({d for v in en.values() for d in v})
        meta[n] = {"from": en_days[0] if en_days else st["date"], "to": en_days[-1] if en_days else st["date"],
                   "sessions_enabled": len(en_days), "accounts": sorted(en) or sorted(set(x["account"])),
                   "on_leaderboard": n in listed, "fills": "costs (LR8)", "limit_fill": "through", "as_live": True,
                   "run": "weekly-aslive", "engine": "Session replay",
                   "live_same_sessions": {"trades": int(len(lv)),
                                          "avg_r": None if not len(lv) else round(float(lv["r"].mean()), 3),
                                          "matched": None if not len(lv) else round(float(lv["m"].mean()), 3),
                                          "extra": None if not len(lv) else
                                          round(max(0.0, (len(x) - float(lv["m"].sum())) / len(lv)), 3)}}
    never = sorted(n for n in listed if n not in setups)
    zero = sorted(n for n in listed if n in setups and not setups[n]["trades"])
    now = pd.Timestamp.now(tz=NY)
    return {"generated": f"{now:%Y-%m-%d %H:%M} ET", "window": f"{days[0]} to {days[-1]}" if days else None,
            "note": ("Session replay (docs/GLOSSARY.md): recorded sessions replayed through the live runner, each "
                     "account's setups as traded that session, full live universe, live poll schedule, recorded quotes "
                     "where logged, LR8 costs on the replay's own fills. Comparison only: weight 0 (config/"
                     "effective_sessions.json); replay results are not live results. " + DISCLAIMER),
            "engine": ENGINE,
            "setups": setups, "meta": meta,
            "coverage": {"accounts": list(board), "sessions": days, "skipped_sessions": skipped,
                         "listed_setups": len(listed),
                         "with_replay": sum(1 for n in listed if n in setups and setups[n]["trades"]),
                         "off_board_with_replay": sum(1 for n in setups if n not in set(listed)),
                         "replayed_zero_trades": zero, "not_replayed": never, "errors": errors,
                         "graveyard": "graveyard" in board}}


# ------------------------------------------------------------------------------------------------------- 5. recheck
def recheck(runs: Path, accounts: list[str], days: list[str], skipped: dict, live_dir: Path, out: Path) -> dict:
    import score

    have = [a for a in accounts if (live_dir / f"{score.BRANCH_DB.get(a, 'mcf-data-' + a)}.db").exists()
            and any((runs / a / d / "stats.json").exists() for d in days)]       # accounts with replayed sessions
    args = ["--run", str(runs), "--dates", f"{days[0]}..{days[-1]}", "--accounts", ",".join(have),
            "--live-dir", str(live_dir), "--out", str(out), "--skip", ",".join(sorted(skipped))]
    import contextlib

    with contextlib.redirect_stdout(sys.stderr):     # stdout carries only the 5-line summary
        score.main(args)
    return json.loads((out / "scorecard.json").read_text())


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--start", default=START)
    ap.add_argument("--end", default=None, help="last session (default: the latest completed one)")
    ap.add_argument("--runs", default=str(store.STORE / "runs" / "weekly-aslive"))
    ap.add_argument("--jobs", type=int, default=max(1, min(4, (os.cpu_count() or 2))))
    ap.add_argument("--graveyard", action="store_true", help="also replay the Graveyard")
    ap.add_argument("--no-replay", action="store_true", help="export / recheck from the cached runs only")
    ap.add_argument("--no-fetch", action="store_true", help="do not git fetch the data branches")
    ap.add_argument("--out", default=str(ROOT / "docs" / "live" / "replay.json"))
    ap.add_argument("--cal-out", default=None, help="default research/replay_cal/weekly/<last session>")
    a = ap.parse_args(argv)

    board = leaderboard(graveyard=a.graveyard)
    accounts = list(board)
    if not a.no_fetch:
        subprocess.run(["git", "-C", str(ROOT), "fetch", "-q", "origin"] +
                       [f"refs/heads/{b}:refs/remotes/origin/{b}" for b in
                        [__import__("score").BRANCH_DB.get(x, f"mcf-data-{x}") for x in accounts]], check=False)
    deepen(a.start)
    days, skipped = sessions(a.start, a.end)
    if not days:
        print("MCF — weekly Session replay: no complete sessions in the window; nothing done. " + DISCLAIMER)
        return 1
    runs = Path(a.runs)
    if not a.no_replay:
        replay(runs, accounts, days, a.jobs)
    ds = [str(d) for d in days]
    tmp = Path(tempfile.mkdtemp(prefix="mcf-journals-"))
    dbs = journals(accounts, tmp)
    out = build(runs, board, ds, skipped, dbs)
    Path(a.out).write_text(json.dumps(out, indent=1, default=str))
    cal_out = Path(a.cal_out or ROOT / "research" / "replay_cal" / "weekly" / ds[-1])
    card = recheck(runs, accounts, ds, skipped, tmp, cal_out)
    p = card["pooled"]
    cov = out["coverage"]
    print(f"MCF — weekly Session replay {ds[0]}..{ds[-1]}: {len(ds)} sessions x {len(accounts)} accounts"
          f" (skipped {len(skipped)}: {', '.join(sorted(skipped)) or 'none'}); errors {len(cov['errors'])}")
    print(f"Leaderboard setups {cov['listed_setups']}: {cov['with_replay']} with replay trades, "
          f"{len(cov['replayed_zero_trades'])} replayed with 0 trades, {len(cov['not_replayed'])} not replayed yet")
    print(f"Replay vs live (pooled): match {p['match']:.1%}, extra {p['extra']:.1%}, R bias {p['bias']:+.3f}R "
          f"[{p['bias_lo']:+.3f}, {p['bias_hi']:+.3f}], daily corr {p['daily_corr']:.2f}")
    tier = "0.35 tier" if p["match"] >= 0.98 and p["extra"] <= 0.02 else ("0.2 tier" if p["match"] >= 0.95 else
                                                                         "below 95%: weight 0")
    print(f"Tier reached: {tier} (config/effective_sessions.json not changed). Files: {a.out}, {cal_out}")
    print(DISCLAIMER)
    return 0


if __name__ == "__main__":
    sys.exit(main())
