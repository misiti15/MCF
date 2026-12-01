"""One trading session split into CI-sized slots, plus pre-market prep and state publishing.

GitHub-hosted jobs run at most 6 hours, so each job trades until the earlier of the close or
`max_job_minutes` after it started, then hands over. Jobs share one concurrency group (never overlap)
and hourly standby triggers keep one queued, so the next job picks up as soon as the previous one ends
— including after a crash or a skipped trigger. Positions keep broker-side stops across handovers;
state is rebuilt from the journal and the broker on every start.

State lives in a checkout of the `mcf-data` branch (`--state-dir`): journal.db, status.json and the
daily universe. The runner pushes status.json every few minutes so the dashboard is near-live.
"""

from __future__ import annotations

import pickle
import subprocess
from pathlib import Path

import pandas as pd

from ..strategies.base import t

NY = "America/New_York"


JOB_LIMIT_MIN = 355          # trade.yml timeout-minutes: GitHub kills the job here
FINAL_PUSH_LEAD_MIN = 20     # HK-FLAT-1113: stop new entries and push journal + status this long before the limit
FLATTEN_ONLY_FROM = "15:50"  # HK-FLAT-1113b: a job started from here on takes no new entries, it only runs the close
LATEST_START = "16:05"       # ... and may still start until close + 5 min (LR7 flatten retry deadline)


def flatten_only(now: pd.Timestamp) -> bool:
    return now.time() >= t(FLATTEN_ONLY_FROM)


def job_deadline(now: pd.Timestamp, live: dict, job_t0: float | None = None) -> pd.Timestamp | None:
    """When a job started at `now` (ET) must hand over, or None if it should not run at all.

    HK-FLAT-1113: `max_job_minutes` counts from when `mcf live` starts, after install + prep (up to ~20 min), so the slot
    could end after the job's 355-min limit and GitHub killed the job before its final journal/status push. With the
    job's own start time (`job_t0`, epoch seconds; trade.yml MCF_JOB_T0) the slot also ends by
    job start + JOB_LIMIT_MIN - FINAL_PUSH_LEAD_MIN, leaving 20 min to stop entries, reconcile, push and hand over."""
    if now.weekday() >= 5 or not (t(live.get("start_from", "08:00")) <= now.time() < t(LATEST_START)):
        return None
    until = now + pd.Timedelta(minutes=live.get("max_job_minutes", 340))
    if job_t0:
        cap = pd.Timestamp(float(job_t0) + (JOB_LIMIT_MIN - FINAL_PUSH_LEAD_MIN) * 60, unit="s", tz="UTC").tz_convert(now.tz)
        until = min(until, cap)
    return until


SETUP_KEYS = ("strategies", "exits", "shorts", "live", "universe")


def freeze_setups(cfg: dict, state_dir: str | Path, now: pd.Timestamp) -> str:
    """Owner rule (2026-10-06): setups change only outside market hours. The first job of a session
    snapshots the setup-defining config to state/setups/<date>.json; every later job that day trades
    that snapshot, so an edit merged during market hours waits for the next session."""
    import json

    d = Path(state_dir) / "setups"
    d.mkdir(parents=True, exist_ok=True)
    snap = d / f"{now.date()}.json"
    if snap.exists():
        frozen = json.loads(snap.read_text())
        changed = [k for k in SETUP_KEYS if cfg.get(k) != frozen.get(k)]
        cfg.update({k: frozen[k] for k in SETUP_KEYS if k in frozen})
        if "rotation" in frozen:
            cfg["rotation"] = frozen["rotation"]
        return (f"setups frozen for {now.date()} (snapshot {snap.name})"
                + (f"; ignoring intraday edits to: {', '.join(changed)}" if changed else ""))
    from ..rotation import apply as rotation

    rot = cfg.get("rotation") or {}
    if rot.get("session") != now.date().isoformat():   # load_config resolved another day: resolve for THIS session
        rot = rotation(cfg, now.date())                 # benched / guest windows (logged in the snapshot)
    try:   # C3-ROT (owner 2026-11-18): family caps (2 CWT14 arena-wide, 6 GEN per arena account) for THIS session
        from ..rotation import family_caps

        family_caps(cfg, now.date())
        rot = cfg.get("rotation") or rot
    except Exception as e:     # never fatal: the session trades its configured setups without the caps
        print(f"family caps skipped: {type(e).__name__}: {e}")
    try:   # GY foot race (owner FOOTRACE 2026-11-19): Graveyard leaders first, the rest rotate by whole sessions
        from ..report.footrace import apply_gy

        apply_gy(cfg, now.date())
        rot = cfg.get("rotation") or rot
    except Exception as e:     # never fatal: every Graveyard setup plays (today's behaviour)
        print(f"GY foot race skipped: {type(e).__name__}: {e}")
    try:   # ARENA-1201 TOP30 (owner 2026-12-01): the top-30 setups first in line (setup_order) in every testing account
        from ..rotation import apply_priority

        apply_priority(cfg, now.date())
        rot = cfg.get("rotation") or rot
    except Exception as e:     # never fatal: the configured order stays
        print(f"top-30 priority skipped: {type(e).__name__}: {e}")
    snap.write_text(json.dumps({**{k: cfg.get(k) for k in SETUP_KEYS}, "rotation": rot}, indent=1, default=str))
    extra = ""
    fb = sum(len(v) for v in (rot.get("family_benched") or {}).values())
    if fb:
        extra += f"; family-capped {fb} (C3-ROT)"
    fr = rot.get("footrace") or {}
    if fr:
        extra += (f"; GY foot race: {len(fr.get('leaders') or [])} leaders, {len(fr.get('benched') or [])} benched"
                  if fr.get("applied") else f"; GY foot race not applied ({fr.get('why')})")
    if rot["benched"] or rot["away"] or rot["guests"]:
        extra += (f"; benched {len(rot['benched'])}, away {len(rot['away'])}, guests {len(rot['guests'])}"
                 + (f" (benched: {', '.join(rot['benched'])})" if rot["benched"] else ""))
    return f"setups snapshot written for {now.date()} ({len([s for s in cfg['strategies'].values() if s.get('enabled')])} enabled{extra})"


def priors_path(state_dir: str | Path, day) -> Path:
    return Path(state_dir) / "cache" / f"priors-{day}.pkl"


def prep(cfg: dict, state_dir: str | Path, day, log=print) -> dict:
    """Build today's universe and priors once (the afternoon job reuses them via the CI cache)."""
    from ..data.priors import build_priors
    from ..data.universe import build_universe

    p = priors_path(state_dir, day)
    if p.exists():
        log(f"prep: reusing {p}")
        return pickle.loads(p.read_bytes())
    p.parent.mkdir(parents=True, exist_ok=True)
    uni = build_universe(cfg, str(Path(state_dir) / "universe.csv"))
    log(f"prep: universe {len(uni)} symbols {uni.tier.value_counts().to_dict()}")
    exact = sorted({s for st in cfg["strategies"].values() if st.get("enabled") for s in st.get("symbols", [])})
    pri = build_priors(uni.symbol.tolist(), day, feed=cfg["data"]["feed"], exact_symbols=exact, log=log)
    p.write_bytes(pickle.dumps(pri))
    return pri


class Publisher:
    """Commit + push files in the state checkout. Failures are logged, never fatal."""

    def __init__(self, state_dir: str | Path, enabled: bool = True):
        self.dir = Path(state_dir)
        self.enabled = enabled and (self.dir / ".git").exists()

    def _git(self, *args) -> bool:
        r = subprocess.run(["git", "-C", str(self.dir), *args], capture_output=True, text=True)
        if r.returncode:
            print(f"git {' '.join(args[:2])} failed: {r.stderr.strip()[:200]}")
        return r.returncode == 0

    def push(self, paths: list[str], message: str):
        if not self.enabled:
            return
        paths = [p for p in paths if (self.dir / p).exists()]
        if not paths:
            return
        self._git("add", *paths)
        if subprocess.run(["git", "-C", str(self.dir), "diff", "--cached", "--quiet"]).returncode == 0:
            return
        self._git("-c", "user.name=mcf-bot", "-c", "user.email=mcf-bot@users.noreply.github.com",
                  "commit", "-q", "-m", message)
        branch = subprocess.run(["git", "-C", str(self.dir), "rev-parse", "--abbrev-ref", "HEAD"],
                                capture_output=True, text=True).stdout.strip() or "mcf-data"
        for _ in range(3):
            if self._git("push", "-q", "origin", f"HEAD:{branch}"):
                return
            # the rebase re-commits, so it needs the bot identity too (2026-10-19: without it the rebase stopped
            # half-way and every later push of the day failed); a rebase that still fails is aborted
            if not self._git("-c", "user.name=mcf-bot", "-c", "user.email=mcf-bot@users.noreply.github.com",
                             "pull", "-q", "--rebase", "origin", branch):
                self._git("rebase", "--abort")
