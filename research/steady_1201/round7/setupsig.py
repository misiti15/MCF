"""ROUND 7: MCF setup signals as features. Every enabled `type: lab` setup in config/account_*.yaml and
config/default.yaml (the same LabStrategy semantics: mask over the lab feature frame = mcf.research.heat.heat_frame +
mcf.research.setup_lab.extra_features on continuous RTH 5-minute bars; YAML window, min_adv, symbols, prefilter and
context columns applied; decision = bar close tod). Groups: GEN (account_gen), GY (graveyard only), ACTIVE (every
other account). The masks are evaluated per symbol on the whole history (every feature is causal, as
mcf/replay/fast.py relies on), and only bars with tod <= the decision time are used, so nothing after the decision
minute is read. Educational only - not financial advice."""
import glob
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[3]
GEOMK = {"t1s1": (1.0, 1.0), "t05s1": (0.5, 1.0), "t1s05": (1.0, 0.5), "t05s05": (0.5, 0.5), "hold": (99.0, 1.0),
         "holdtr": (99.0, 1.0), "S": (99.0, 1.0)}


def registry():
    rows = {}
    files = sorted(glob.glob(str(ROOT / "config/account_*.yaml"))) + [str(ROOT / "config/default.yaml")]
    for f in files:
        acct = Path(f).stem.replace("account_", "")
        c = yaml.safe_load(open(f))
        st = c.get("strategies") or {}
        items = st.items() if isinstance(st, dict) else [(s.get("name"), s) for s in st]
        for n, s in items:
            if not isinstance(s, dict) or s.get("enabled", True) is False or s.get("type") != "lab":
                continue
            r = rows.setdefault(n, dict(name=n, module=s["module"], accts=set(), window=s.get("window"),
                                        min_adv=float(s.get("min_adv") or 0), symbols=s.get("symbols"),
                                        prefilter=s.get("prefilter"), context=s.get("context"), geom=s.get("geom")))
            r["accts"].add(acct)
    out = []
    for r in rows.values():
        a = r["accts"]
        r["group"] = "GEN" if "gen" in a else ("GY" if a == {"graveyard"} else "ACTIVE")
        out.append(r)
    return sorted(out, key=lambda r: r["name"])


def load_modules(reg):
    mods = []
    for r in reg:
        p = ROOT / r["module"]
        try:
            sys.path.insert(0, str(p.parent))
            spec = importlib.util.spec_from_file_location(f"r7lab_{abs(hash(r['name']))}", p)
            m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
            side = 1 if m.SIDE == "long" else -1
            geom = r["geom"] or getattr(m, "GEOM", "t1s1")
            syms = r["symbols"]
            if syms == "module":
                syms = getattr(m, "SYMBOLS", None)
            elif isinstance(syms, str):
                syms = [syms]
            ctx = r["context"]
            if ctx is True:
                ctx = ["spy_fo", "qqq_fo", "breadth", "breadth_open", "qqq_vwap"]
            mods.append(dict(r, mod=m, side=side, geomk=GEOMK.get(geom, (1.0, 1.0)), geom_name=geom,
                             symset=None if syms is None else frozenset(map(str, syms)), ctx=list(ctx or [])))
        except Exception as e:  # noqa: BLE001
            mods.append(dict(r, mod=None, err=repr(e)[:200]))
    return mods


def frame(d5):
    """lab feature frame for one symbol's continuous RTH 5-minute bars (as LabStrategy.generate / history2y)."""
    from mcf.research.heat import heat_frame
    from mcf.research.setup_lab import extra_features
    f = heat_frame(d5)
    f = f.join(extra_features(d5, f))
    f["volume"] = d5["volume"].to_numpy(float)
    return f
