"""Pre-live Session replay recorder for Setup Generator (GEN) batches (owner 2026-12-27: "replay each new Setup
Generator batch before it goes live and record the results only").

RECORD ONLY. No setup is blocked, changed or delayed by this script; it never edits configs, assignments, the ledger,
decisions or weights, places no orders and sends no messages. The rows are research data for a later test of whether
replay can flag bad setups (research/replay_filter_1227/NOTES.md, A-design/SHADOW_TEST.md, PREREG.md).

What it does:
  1. setups   = the ids given (--setups, or every `strategies.<id> (<account>)` line of the ledger entry --batch names),
                each with its TARGET account; the block is read from that account's config in this checkout (today's
                files, i.e. the rules the setup goes live under). --block-file takes blocks for setups not placed yet.
  2. sessions = the --sessions (default 20) most recent COMPLETED sessions strictly BEFORE the planned live start
                (--live-start), packs fetched after the close only (half days: 13:05 ET); the locked block
                2024-11-01..2025-02-28 is never read (store.check_dates).
  3. replay   = the weekly replay engine (mcf/replay, as research/replay_weekly/run.py uses it: live runner on the
                recorded session pack, full live universe, live poll schedule, calibrated livecal params_v2, production
                fills, exchange-calendar close so half days flatten at 12:55) on the CURRENT config of the account with
                every other setup of the account switched off. Default (pooled): the whole batch runs together in ONE
                host account (the most common target), because every testing account runs the same ARENA rulebook (U2:
                1R 0.125%, 400 slots, -2R per-setup stop, -20R halt, SHOCK-V, cost filter) and one account-session costs
                ~10 CPU-minutes on the full universe; the batch's setups then share that host's slots / halt with each
                other only. --per-account replays each target account separately (same rules, ~N accounts x the cost).
                One process per (account, session); cached.
  4. record   = one row per setup APPENDED to research/replay_prelive/records.jsonl (never overwritten; an existing
                (setup, batch, window) row is skipped): trades, avg R, total R, avg R w/o best day, best-day share,
                day t, avg R w/o top 2 days, cost share, trades per session, all R after LR8 costs on the replay's own
                fills (research/replay_cal/score.py `lots`), plus run date, engine, commit and planned live start.
                Rows recorded after the live start carry flag "late: post-start" (the replay window is still strictly
                before the start, so no live session is in it).

Source name: "Session replay (pre-live)" (docs/GLOSSARY.md: Session replay). Weight 0 (config/effective_sessions.json);
never blended with Live. Educational only - not financial advice.

    python research/replay_prelive/run.py --batch GEN-WEEKLY-1227 --live-start 2026-12-28 [--jobs 3]
    python research/replay_prelive/run.py --batch X --live-start D --setups id1@testingd,id2@explore1 [--block-file f.json]
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from datetime import date, datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "research" / "replay_cal"))
from mcf.analytics.robust import day_t_daily, wo_top_days  # noqa: E402
from mcf.replay import store  # noqa: E402

NY = "America/New_York"
PARAMS = "research/replay_cal/params_v2.json"
SOURCE = "Session replay (pre-live)"
ENGINE = ("mcf/replay live runner, calibrated (livecal params_v2), full live universe, target account's current config "
          "with only the batch's setups enabled, production fills, LR8 costs on replay fills, exchange-calendar close")
RECORDS = ROOT / "research" / "replay_prelive" / "records.jsonl"
DISCLAIMER = "Educational only - not financial advice."
LEDGER_KEY = re.compile(r"^strategies\.(\S+) \((\w+)\)$")


def log(*a):
    print(*a, file=sys.stderr, flush=True)


# ---------------------------------------------------------------------------------------------------------- setups
def from_ledger(batch: str, ledger: Path = ROOT / "research" / "ledger.jsonl") -> tuple[dict[str, str], str | None]:
    """{setup: target account} of the ledger entry whose code is `batch` (Gen switch-off lines skipped), and its
    effective date."""
    out, eff = {}, None
    for line in ledger.read_text().splitlines():
        if not line.strip():
            continue
        e = json.loads(line)
        if e.get("code") != batch:
            continue
        eff = e.get("effective")
        for k in e.get("patch") or {}:
            m = LEDGER_KEY.match(k)
            if m and m.group(2) != "gen" and not m.group(1).endswith(".enabled"):
                out[m.group(1)] = m.group(2)
    return out, eff


def parse_setups(spec: str) -> dict[str, str]:
    out = {}
    for part in [p for p in spec.split(",") if p.strip()]:
        sid, _, acct = part.strip().rpartition("@")
        if not sid:
            raise SystemExit(f"--setups wants id@account, got {part!r}")
        out[sid] = acct
    return out


# -------------------------------------------------------------------------------------------------------- sessions
def window(live_start: str, n: int) -> tuple[list[date], dict[str, str]]:
    """The n most recent sessions with a complete pack strictly before live_start, and the ones skipped."""
    import importlib.util

    spec = importlib.util.spec_from_file_location("replay_weekly_run", ROOT / "research" / "replay_weekly" / "run.py")
    wk = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(wk)
    pack_complete = wk.pack_complete      # research/replay_weekly/run.py: same completeness rule as the weekly refresh

    hi = pd.Timestamp(live_start).date()
    cands = [d for d in store.sessions(str(store.PACK_START), str(hi)) if d < hi and not (store.LOCK_A <= d <= store.LOCK_B)]
    cands = cands[-(n + 6):]                                  # a few spares for missing / partial packs
    store.pull_packs(cands, log=log)
    out, skipped = [], {}
    for d in reversed(cands):
        if len(out) >= n:
            break
        if not store.pack_path(d).exists():
            if store.frozen_setups(d, "origin/mcf-data") is not None:     # live traded that day: the pack is missing
                skipped[str(d)] = "no session pack published (store-bars)"
            continue                                                       # else a holiday / no session
        ok, why = pack_complete(d)
        if ok:
            out.append(d)
        else:
            skipped[str(d)] = why
    return sorted(out), skipped


# ---------------------------------------------------------------------------------------------------------- replay
def one(job: dict) -> dict:
    """One (account, session): today's account config, only the batch's setups enabled, calibrated replay -> files."""
    from mcf.replay import harness, livecal

    acct, d, out = job["account"], pd.Timestamp(job["day"]).date(), Path(job["out"])
    if (out / "stats.json").exists():
        return json.loads((out / "stats.json").read_text())
    try:
        cfg = harness.account_config(acct, d, as_live=False)
        blocks = job.get("blocks") or {}
        for k in list(cfg["strategies"]):
            cfg["strategies"][k] = {**(cfg["strategies"][k] or {}), "enabled": False}
        for sid in job["setups"]:
            b = blocks.get(sid) or (cfg["strategies"].get(sid) and {**cfg["strategies"][sid]})
            if not b:
                raise KeyError(f"{sid}: no block in config/account_{acct}.yaml and none in --block-file")
            cfg = harness.add_setup(cfg, sid, block={k: v for k, v in b.items() if k != "enabled"})
        branch = harness.data_branch(acct)
        bars, priors, notes = harness.session_inputs(cfg, d, universe="live", branch=branch)
        params = livecal.load_params(str(ROOT / PARAMS))
        hook = livecal.Calibrator(params, branch, d)
        short = livecal.shortable_for(params, branch, d)
        res = harness.run_session(cfg, d, bars, priors, fills="costs", limit_fill="through", exact=False, check=0,
                                  log=lambda m: None, hook=hook, shortable=short)
        res["stats"]["inputs"] = notes
        res["stats"]["prelive_setups"] = list(job["setups"])
        harness.write(res, out)
        (out / "error.json").unlink(missing_ok=True)
        return res["stats"]
    except Exception as e:  # one bad session must not stop the run; retried next time (no stats.json)
        import traceback

        err = {"day": str(d), "account": acct, "error": f"{type(e).__name__}: {e}", "trace": traceback.format_exc()[-1500:]}
        out.mkdir(parents=True, exist_ok=True)
        (out / "error.json").write_text(json.dumps(err, indent=1))
        return err


def target_blocks(setups: dict[str, str], given: dict) -> dict:
    """Each setup's block from its TARGET account's config in this checkout (so a pooled run uses the exact block the
    setup goes live with); setups already in `given` (--block-file) are left to it."""
    from mcf.replay import harness

    out, cfgs = {}, {}
    for sid, acct in setups.items():
        if sid in given:
            continue
        if acct not in cfgs:
            cfgs[acct] = harness.account_config(acct)
        b = (cfgs[acct].get("strategies") or {}).get(sid)
        if not b:
            raise SystemExit(f"{sid}: no block in config/account_{acct}.yaml; pass --block-file")
        out[sid] = dict(b)
    return out


def run_all(jobs: list[dict], n: int) -> None:
    """One child process per (account, session) so an out-of-memory kill loses one pair only."""
    from concurrent.futures import ThreadPoolExecutor

    todo = [j for j in jobs if not (Path(j["out"]) / "stats.json").exists()]
    log(f"replay: {len(todo)} account-sessions to run ({len(jobs) - len(todo)} cached), {n} at a time")
    env = {**os.environ, "PYTHONPATH": str(ROOT) + os.pathsep + os.environ.get("PYTHONPATH", "")}

    def go(j):
        r = subprocess.run([sys.executable, __file__, "_one", json.dumps(j)], cwd=ROOT, env=env, capture_output=True,
                           text=True)
        ok = (Path(j["out"]) / "stats.json").exists()
        log(f"replay: {j['account']} {j['day']} {'ok' if ok else 'FAILED (exit ' + str(r.returncode) + ') ' + r.stderr[-300:]}")

    with ThreadPoolExecutor(max_workers=max(1, n)) as ex:
        list(ex.map(go, todo))


# ----------------------------------------------------------------------------------------------------------- score
def lots_with_cost(tr: pd.DataFrame) -> pd.DataFrame:
    """score.lots plus each lot's LR8 cost in R (for the cost share)."""
    import score  # research/replay_cal/score.py

    L = score.lots(tr)
    if not len(L):
        return L.assign(cost_r=[])
    cost = {}
    key = tr["date"].astype(str).str[:10] + "|" + tr["broker_order_id"].astype(str)
    for oid, g in tr.groupby(key):
        f = g.iloc[0]
        e, s = float(f["entry"]), float(f["stop"])
        q = float(pd.to_numeric(g["shares"], errors="coerce").abs().sum())
        risk = abs(e - s) * q
        parts = [p for _, row in g.iterrows() for p in score.C.parts_from_row(row)]
        c = score.C.lot_costs(int(f["side"]), e, q, parts, f.get("target"), str(f["date"])[:10], score.MODEL)["total"]
        cost[oid] = c / risk if risk > 0 else np.nan
    return L.assign(cost_r=L["oid"].map(cost))


def setup_row(L: pd.DataFrame, n_sessions: int) -> dict:
    if not len(L):
        return {"trades": 0, "sessions_traded": 0, "avg_r": None, "total_r": 0.0, "avg_r_wo_best_day": None,
                "best_day_share": None, "day_t": None, "avg_r_wo_top2_days": None, "cost_r_avg": None,
                "cost_share": None, "trades_per_session": 0.0, "win_rate": None}
    L = L.dropna(subset=["r"])
    days = {d: [len(g), float(g["r"].sum())] for d, g in L.groupby("day")}
    tot = float(L["r"].sum())
    best = max(v[1] for v in days.values())
    gross = (L["r"] + L["cost_r"].fillna(0)).abs().sum()
    r3 = lambda v: None if v is None or (isinstance(v, float) and not np.isfinite(v)) else round(float(v), 3)  # noqa: E731
    return {"trades": int(len(L)), "sessions_traded": len(days), "avg_r": r3(L["r"].mean()), "total_r": r3(tot),
            "avg_r_wo_best_day": r3(wo_top_days(days, 1)),
            "best_day_share": r3(best / tot) if tot > 0 else None,      # n/a when the total is not positive
            "day_t": r3(day_t_daily(days)), "avg_r_wo_top2_days": r3(wo_top_days(days, 2)),
            "cost_r_avg": r3(L["cost_r"].mean()),
            "cost_share": r3(L["cost_r"].sum() / gross) if gross > 0 else None,   # LR8 cost / gross |R| before costs
            "trades_per_session": r3(len(L) / max(1, n_sessions)), "win_rate": r3((L["r"] > 0).mean())}


DEADLINE_ET = "09:00"            # WK-08 (2027-01-02): the record should exist before 09:00 ET of the first live session
CPU_MIN_PER_SESSION = 10.0       # measured: ~10 CPU-minutes per account-session on the full universe
SETUP_MIN = 5.0                  # install, packs, priors


def timing(now, live_start) -> dict:
    """When a row is written, relative to the batch's first live session (record only; nothing is blocked).
    flag: `pre-start` before the live-start day, `late: post-start` on or after it (unchanged).
    before_0900_et: written before 09:00 ET of the live-start day - the deadline a pre-live record should meet."""
    ts = pd.Timestamp(now)
    ts = (ts.tz_localize("UTC") if ts.tzinfo is None else ts).tz_convert(NY)
    start = pd.Timestamp(f"{pd.Timestamp(str(live_start)).date()} {DEADLINE_ET}", tz=NY)
    return {"flag": "late: post-start" if ts.date() >= start.date() else "pre-start",
            "recorded_et": ts.strftime("%Y-%m-%d %H:%M ET"), "before_0900_et": bool(ts < start)}


def eta(now, live_start, todo: int, jobs: int) -> dict:
    """Estimated finish of `todo` account-sessions at `jobs` in parallel, and the latest start that still meets the
    09:00 ET deadline. An estimate for the start-of-run warning only; the run goes ahead either way."""
    ts = pd.Timestamp(now)
    ts = (ts.tz_localize("UTC") if ts.tzinfo is None else ts).tz_convert(NY)
    need = pd.Timedelta(minutes=SETUP_MIN + CPU_MIN_PER_SESSION * -(-int(todo) // max(1, int(jobs))))
    start = pd.Timestamp(f"{pd.Timestamp(str(live_start)).date()} {DEADLINE_ET}", tz=NY)
    return {"minutes": round(need.total_seconds() / 60), "finish_et": (ts + need).strftime("%Y-%m-%d %H:%M ET"),
            "latest_start_et": (start - need).strftime("%Y-%m-%d %H:%M ET"), "on_time": bool(ts + need <= start)}


def signal_day_fields(L: pd.DataFrame, window_days: list[str], buckets: dict | None = None) -> dict:
    """WK-06 (record only, weight 0): the sessions replayed, the sessions with >= 1 replay trade ("signal-days") and
    their split by SPY day type (mcf/report/daytype.py cache docs/live/spy_daytypes.json: 09:50 -> close, up / flat /
    down; no fetch here - sessions missing from the cache count as 'unknown')."""
    from mcf.report import daytype as DTY
    from mcf.research.generator.tags import day_type_split

    sig = sorted({str(d)[:10] for d in L["day"]}) if len(L) and "day" in L else []
    if buckets is None:
        buckets = {d: v.get("bucket") for d, v in DTY._read_cache(DTY.CACHE).items()}
    return {"window_days": [str(d)[:10] for d in window_days], "signal_days": sig,
            "signal_days_by_day_type": day_type_split(sig, window_days, buckets),
            "day_type_basis": "SPY 09:50 -> close, up > +0.3% / down < -0.3% (mcf/report/daytype.py); display only"}


def commit() -> str:
    r = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--short=10", "HEAD"], capture_output=True, text=True)
    return r.stdout.strip() or "unknown"


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["_one"]:
        st = one(json.loads(argv[1]))
        return 1 if "error" in st else 0
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--batch", required=True, help="batch code, e.g. GEN-WEEKLY-1227 (the ledger code "
                    "when placed); several codes with the same live start, comma-separated, are replayed together")
    ap.add_argument("--live-start", help="planned first live session (default: the ledger entry's effective date)")
    ap.add_argument("--setups", help="id@account,... (default: the ledger entry's placements)")
    ap.add_argument("--block-file", help="JSON {setup: strategies block} for setups not in the account config yet")
    ap.add_argument("--sessions", type=int, default=20)
    ap.add_argument("--jobs", type=int, default=max(1, min(3, (os.cpu_count() or 2) - 1)))
    ap.add_argument("--runs", default=str(store.STORE / "runs" / "prelive"))
    ap.add_argument("--records", default=str(RECORDS))
    ap.add_argument("--note", default="")
    ap.add_argument("--allow-partial", action="store_true", help="record even if some account-sessions failed")
    ap.add_argument("--per-account", action="store_true", help="replay each target account separately (default: pool "
                    "the batch in one host account; all testing accounts share the ARENA rulebook)")
    a = ap.parse_args(argv)

    codes = [c.strip() for c in a.batch.split(",") if c.strip()]
    led, batch_of, effs = {}, {}, set()
    for c in codes:
        s_, e_ = from_ledger(c)
        led.update(s_)
        batch_of.update({k: c for k in s_})
        if e_:
            effs.add(e_)
    if len(effs) > 1 and not a.live_start:
        raise SystemExit(f"batches {codes} have different live starts {sorted(effs)}: run them separately")
    eff = next(iter(effs), None)
    setups = parse_setups(a.setups) if a.setups else led
    live_start = a.live_start or eff
    if not setups or not live_start:
        print(f"MCF — pre-live replay: no setups / live start for {a.batch}; nothing recorded. {DISCLAIMER}")
        return 1
    blocks = json.loads(Path(a.block_file).read_text()) if a.block_file else {}
    blocks = {**target_blocks(setups, blocks), **blocks}
    days, skipped = window(live_start, a.sessions)
    if not days:
        print(f"MCF — pre-live replay: no complete sessions before {live_start}; nothing recorded. {DISCLAIMER}")
        return 1
    by_acct: dict[str, list[str]] = {}
    for sid, acct in setups.items():
        by_acct.setdefault(acct, []).append(sid)
    host_of = {sid: acct for sid, acct in setups.items()}
    if not a.per_account:
        host = sorted(by_acct, key=lambda x: (-len(by_acct[x]), x))[0]
        by_acct = {host: sorted(setups)}
        host_of = {sid: host for sid in setups}
    tag = re.sub(r"[^A-Za-z0-9_.-]", "_", a.batch)
    runs = Path(a.runs) / tag
    jobs = [dict(account=acct, day=str(d), setups=sorted(ids), blocks={i: blocks[i] for i in ids if i in blocks},
                 out=str(runs / acct / str(d))) for acct, ids in sorted(by_acct.items()) for d in days]
    todo = sum(1 for j in jobs if not (Path(j["out"]) / "stats.json").exists())
    e = eta(datetime.now(timezone.utc), live_start, todo, a.jobs)
    log(f"timing: {todo} account-sessions at {a.jobs} jobs ~ {e['minutes']} min, estimated finish {e['finish_et']}; "
        f"deadline {DEADLINE_ET} ET on {live_start} (latest start {e['latest_start_et']})")
    if not e["on_time"]:
        log(f"timing: LATE START - the record will land after {DEADLINE_ET} ET of the live start; it is still written "
            f"(record only). Start the replay from the batch's branch before the merge (RUN.md 'When').")
    run_all(jobs, a.jobs)

    import score

    errors, rows = [], []
    lots_by_acct = {}
    for acct in by_acct:
        parts = []
        for d in days:
            p = runs / acct / str(d)
            if not (p / "stats.json").exists():
                ej = p / "error.json"
                errors.append(f"{acct} {d}: " + (json.loads(ej.read_text()).get("error", "?") if ej.exists() else "not run"))
                continue
            f = p / "trades.csv.gz"
            t = pd.read_csv(f) if f.exists() else pd.DataFrame()
            t = t[t["broker_order_id"].notna()] if len(t) else t
            if len(t):
                parts.append(lots_with_cost(t.assign(date=str(d))))
        lots_by_acct[acct] = pd.concat(parts, ignore_index=True) if parts else pd.DataFrame(columns=["setup", "day", "r", "cost_r"])
    if errors and not a.allow_partial:
        for e in errors[:10]:
            log("error:", e)
        print(f"MCF — pre-live replay {a.batch}: {len(errors)} account-sessions failed; NOTHING recorded (re-run: finished "
              f"sessions are cached; --allow-partial records anyway with the failed count in each row). {DISCLAIMER}")
        return 1
    path = Path(a.records)
    path.parent.mkdir(parents=True, exist_ok=True)
    have = set()
    if path.exists():
        for line in path.read_text().splitlines():
            if line.strip():
                x = json.loads(line)
                have.add((x.get("setup"), x.get("batch"), x.get("window_from"), x.get("window_to")))
    now = datetime.now(timezone.utc)
    when = timing(now, live_start)
    done_sessions = {acct: [str(d) for d in days if (runs / acct / str(d) / "stats.json").exists()] for acct in by_acct}
    for sid, acct in sorted(setups.items(), key=lambda kv: kv[0]):
        h = host_of[sid]
        n_ok = len(done_sessions[h])
        L = lots_by_acct[h]
        row = {"setup": sid, "batch": batch_of.get(sid, codes[0]), "account": acct, "replayed_in": h,
               "replay_mode": "per-account" if a.per_account else f"pooled batch ({len(setups)} setups) in one host account",
               "source": SOURCE,
               "window_from": str(days[0]), "window_to": str(days[-1]), "sessions": n_ok,
               "sessions_wanted": a.sessions, "sessions_failed": len(days) - n_ok,
               **setup_row(L[L["setup"] == sid] if len(L) else L, n_ok),
               "planned_live_start": str(live_start), "run_date": now.strftime("%Y-%m-%dT%H:%MZ"),
               "flag": when["flag"], "recorded_et": when["recorded_et"], "before_0900_et": when["before_0900_et"],
               "engine": ENGINE, "commit": commit(), "params": PARAMS, "costs": "LR8 (research/replay_cal/score.py lots)",
               "skipped_sessions": skipped, "note": a.note, "weight": 0, "disclaimer": DISCLAIMER}
        row.update(signal_day_fields(L[L["setup"] == sid] if len(L) else L, done_sessions[h]))   # WK-06 tags
        if (sid, row["batch"], row["window_from"], row["window_to"]) in have:
            log(f"record: {sid} already recorded for this batch and window; skipped (rows are never overwritten)")
            continue
        rows.append(row)
    with path.open("a") as fh:
        for r in rows:
            fh.write(json.dumps(r, default=str) + "\n")
    rated = [r for r in rows if r["trades"]]
    print(f"MCF — pre-live replay {a.batch}: {len(rows)} rows appended to {path.relative_to(ROOT) if path.is_relative_to(ROOT) else path} "
          f"({days[0]}..{days[-1]}, {len(days)} sessions; {len(rated)} setups traded; errors {len(errors)}). "
          f"Record only: nothing blocked or changed. {DISCLAIMER}")
    for e in errors[:10]:
        log("error:", e)
    return 0


if __name__ == "__main__":
    sys.exit(main())
