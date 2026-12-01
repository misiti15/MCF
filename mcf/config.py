"""Configuration loading: config/default.yaml merged with config/local.yaml and env vars."""

from __future__ import annotations

import os
from copy import deepcopy
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parent.parent
CONFIG_DIR = ROOT / "config"


def _merge(base: dict, override: dict) -> dict:
    out = deepcopy(base)
    for k, v in (override or {}).items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = _merge(out[k], v)
        else:
            out[k] = v
    return out


def load_config(path: str | Path | None = None, asof=None) -> dict[str, Any]:
    """default.yaml + account overlay + local.yaml (+ `path`), with date-scoped setup rotation (mcf/rotation.py:
    `benched` / `guest` windows) resolved for session `asof` (default $MCF_ASOF, else today in New York)."""
    with open(CONFIG_DIR / "default.yaml") as f:
        cfg = yaml.safe_load(f)
    named = os.environ.get("MCF_ACCOUNT")
    acct = named or "primary"
    # ARENA-1201 (owner 2026-12-01): Testing H (key `primary`, was "Primary") has its own overlay,
    # config/account_primary.yaml, read when the account is named (every trade / eod / kill / watchdog job sets
    # MCF_ACCOUNT). With MCF_ACCOUNT unset, default.yaml alone is the neutral base (tests, research tools).
    acct_file = CONFIG_DIR / f"account_{acct}.yaml" if named else None
    for extra in (acct_file, CONFIG_DIR / "local.yaml", Path(path) if path else None):
        if extra and extra.exists():
            with open(extra) as f:
                over = yaml.safe_load(f) or {}
            cfg = _merge(cfg, over)
            if extra is acct_file and over.get("strategies_exclusive"):
                # opt-in (Setup Generator account, 2026-10-19): only the overlay's own setups may run; every setup of
                # config/default.yaml the overlay does not list is switched off, including ones added there later
                own = set((over.get("strategies") or {}))
                for k in list(cfg.get("strategies") or {}):
                    if k not in own:
                        cfg["strategies"][k] = {**(cfg["strategies"][k] or {}), "enabled": False}
    cfg["account_name"] = acct
    from .rotation import apply as _rotation

    _rotation(cfg, asof)   # GY-BENCH (owner 2026-11-16): benched / guest windows for this session
    feed = os.environ.get("ALPACA_DATA_FEED")
    if feed:
        cfg["data"]["feed"] = feed
    return cfg


def load_dotenv(path: Path = ROOT / ".env") -> None:
    """Minimal .env loader so we don't need python-dotenv."""
    if not path.exists():
        return
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip())
