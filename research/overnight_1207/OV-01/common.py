"""OV-01 / OV-02 shared loader (research only). Reuses the repo engines: mcf.report.c20.read_journals (closed live lots,
run_id=1, LR8 R after costs, identical signals once) and mcf.report.primary_candidates (walk-forward weekly pick +
account_sim $100k engine) from branch claude/intraday-trading-system-witis4 (loaded read-only from git; not on this
branch yet). Educational only - not financial advice."""
from __future__ import annotations

import importlib.util
import os
import subprocess
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
PC_REV = os.environ.get("PC_REV", "49221f4d62705812035448dd83be3401a145c0c3")   # witis4 tip 2026-12-08
CACHE = Path(os.environ.get("OV_CACHE", str(ROOT.parent / "ov_sel_cache")))
LOCK = ("2024-11-01", "2025-02-28")   # locked holdout: never read / always excluded


def _load_from_git(modname: str, path: str):
    src = subprocess.run(["git", "-C", str(ROOT), "show", f"{PC_REV}:{path}"], capture_output=True, check=True).stdout
    CACHE.mkdir(parents=True, exist_ok=True)
    f = CACHE / (modname.replace(".", "_") + ".py")
    f.write_bytes(src)
    spec = importlib.util.spec_from_file_location(modname, f, submodule_search_locations=None)
    m = importlib.util.module_from_spec(spec)
    m.__package__ = "mcf.report"
    sys.modules[modname] = m
    spec.loader.exec_module(m)
    if hasattr(m, "ROOT"):
        m.ROOT = ROOT
    return m


def engines():
    import mcf.report.c20 as C20  # noqa: F401  (worktree copy; read_journals lacks exit_time on this branch -> patched below)
    WS = _load_from_git("mcf.report.winning_setups", "mcf/report/winning_setups.py")
    C20w = _load_from_git("mcf.report.c20", "mcf/report/c20.py")     # witis4 c20 (adds exit_time to the read)
    PC = _load_from_git("mcf.report.primary_candidates", "mcf/report/primary_candidates.py")
    return C20w, PC


def live_trades(refresh: bool = False) -> pd.DataFrame:
    """Closed live lots of all 10 accounts (run_id=1), LR8 R after costs, identical signals once (C20.read_journals)."""
    f = CACHE / "trades.pkl"
    if f.exists() and not refresh:
        return pd.read_pickle(f)
    C20, _ = engines()
    t = C20.read_journals("origin")["trades"]
    t = t[~t["date"].between(*LOCK)]
    CACHE.mkdir(parents=True, exist_ok=True)
    t.to_pickle(f)
    return t
