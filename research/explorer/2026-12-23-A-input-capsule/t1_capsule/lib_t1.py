"""Shared helpers of T1. Educational only - not financial advice."""
import json, subprocess
from pathlib import Path
import pandas as pd
REPO = "/home/user/MCF"
ACC = {"primary": "mcf-data", **{a: f"mcf-data-{a}" for a in ("testing", "testing2", "gen", "graveyard", "livelab", "explore1", "testingd", "testinge", "testingf")}}
def git(*a, ok=False):
    r = subprocess.run(["git", "-C", REPO, *a], capture_output=True)
    if r.returncode and not ok: raise RuntimeError(r.stderr[:200])
    return None if r.returncode else r.stdout
def setups(acc, d):
    b = git("show", f"origin/{ACC[acc]}:setups/{d}.json", ok=True)
    return None if b is None else b
def session_symbols(W, d):
    """(union of the morning universes, symbols named by enabled frozen setups + SPY/QQQ/IWM)"""
    I = json.loads((Path(W) / "inputs.json").read_text())[d]["universe"]; u = set(); e = {"SPY", "QQQ", "IWM"}
    for a, x in I.items():
        if x: u |= set(pd.read_csv(Path(W) / "universe" / x["file"], keep_default_na=False).symbol.astype(str))
        s = setups(a, d)
        for st in (json.loads(s)["strategies"] if s else {}).values():
            if st and st.get("enabled"):
                for k in ("symbols", "trade_candidates"):
                    if isinstance(st.get(k), list): e |= {str(z) for z in st[k]}
                if st.get("signal_symbol"): e.add(st["signal_symbol"])
    return u, e
def exact_symbols(d):
    e = set()
    for a in ACC:
        s = setups(a, d)
        for st in (json.loads(s)["strategies"] if s else {}).values():
            if st and st.get("enabled") and isinstance(st.get("symbols"), list): e |= {str(z) for z in st["symbols"]}
    return sorted(e)
