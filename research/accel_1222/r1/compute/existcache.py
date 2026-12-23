"""Prototype: incremental cache for screen.existing_keys (generator overlap check). Educational only - not financial advice.
ref_existing_keys = verbatim copy of mcf.research.generator.screen.existing_keys with the config folder as a parameter.
cached_existing_keys = same result; each (setup, month) hit list is cached under a key of
  sha256(module file bytes + all .py beside the module) + window + min_adv + month + frame-file signature + code
  signature (sha256 of every .py under mcf/ and research/history2y/lib.py).
Any change to the module, its folder, the MCF code or the month's frames recomputes that entry."""
import hashlib, json, os
from pathlib import Path
import numpy as np
import yaml

ROOT = Path("/home/user/MCF")

def _accounts():
    return ("primary", "testing", "testing2", "gen", "livelab", "explore1", "testingd", "testinge", "testingf")

def _lab_specs(cfg_dir, accounts, exclude_prefix):
    specs = {}
    base = yaml.safe_load((cfg_dir / "default.yaml").read_text())["strategies"]
    for acct in accounts:
        st = dict(base) if acct == "primary" else {}
        f = cfg_dir / f"account_{acct}.yaml"
        if acct != "primary":
            if not f.exists():
                continue
            st = (yaml.safe_load(f.read_text()) or {}).get("strategies") or {}
        for k, v in st.items():
            if isinstance(v, dict) and v.get("enabled") and not k.startswith(exclude_prefix):
                specs.setdefault(k, v)
    lab = {k: v for k, v in specs.items() if v.get("type") == "lab"}
    return specs, lab

def _key_of(P):
    key_of = {}
    first = np.flatnonzero(np.r_[True, P.sd[1:] != P.sd[:-1]])
    sym = P.sym_names[P.sym_codes[first]]
    dates = P.days[P.day[first]]
    for s, d, k in zip(sym, dates, P.sd[first]):
        key_of[(s, d)] = int(k)
    return key_of

def _hits(f, name, v):
    from mcf.strategies.setups import LabStrategy
    st = LabStrategy(name, v["module"], window=v.get("window"))
    g = f[f["adv20"].to_numpy(float) >= float(v.get("min_adv") or 0)]
    if st.symbols is not None:
        g = g[g["symbol"].isin(st.symbols)]
    g = g.reset_index(drop=True)
    lo, hi = v.get("window") or (950, 1500)
    tod = g["tod"].to_numpy()
    msk = np.asarray(st.mod.mask(g), bool) & (tod >= max(950, lo)) & (tod <= min(1500, hi))
    hit = g.loc[msk, ["symbol", "date"]].drop_duplicates()
    return list(zip(hit["symbol"], hit["date"].astype(str)))

def ref_existing_keys(P, months, cfg_dir, log=print, accounts=_accounts(), exclude_prefix="GEN-"):
    specs, lab = _lab_specs(cfg_dir, accounts, exclude_prefix)
    skipped = sorted(set(specs) - set(lab))
    lib = __import__("mcf.research.arena.data", fromlist=["_lib"])._lib()
    key_of = _key_of(P)
    out = {k: set() for k in lab}
    for m in months:
        f = lib.load_month(m, context=True)
        f["symbol"] = f["symbol"].astype(str)
        for name, v in lab.items():
            try:
                for s, d in _hits(f, name, v):
                    k = key_of.get((s, d))
                    if k is not None:
                        out[name].add(k)
            except Exception as e:  # noqa: BLE001
                skipped.append(f"{name} ({type(e).__name__})")
    return {k: np.array(sorted(v), np.int64) for k, v in out.items()}, sorted(set(skipped))

_CODESIG = None
def code_sig():
    global _CODESIG
    if _CODESIG is None:
        h = hashlib.sha256()
        for p in sorted((ROOT / "mcf").rglob("*.py")) + [ROOT / "research/history2y/lib.py"]:
            h.update(str(p.relative_to(ROOT)).encode()); h.update(p.read_bytes())
        _CODESIG = h.hexdigest()
    return _CODESIG

def month_sig(m):
    d = ROOT / "research/history2y/data"
    fs = sorted((d / "frames" / f"month={m}").glob("*")) + [d / "context" / f"month={m}.parquet"]
    return hashlib.sha256(json.dumps([(p.name, p.stat().st_size, p.stat().st_mtime_ns) for p in fs]).encode()).hexdigest()

def mod_sig(module):
    p = Path(module)
    p = p if p.is_absolute() else ROOT / p
    h = hashlib.sha256(p.read_bytes())
    for q in sorted(p.parent.glob("*.py")):
        h.update(q.name.encode()); h.update(q.read_bytes())
    return h.hexdigest()

def cached_existing_keys(P, months, cfg_dir, cache_dir, log=print, accounts=_accounts(), exclude_prefix="GEN-"):
    cache_dir = Path(cache_dir); cache_dir.mkdir(parents=True, exist_ok=True)
    specs, lab = _lab_specs(cfg_dir, accounts, exclude_prefix)
    skipped = sorted(set(specs) - set(lab))
    key_of = _key_of(P)
    out = {k: set() for k in lab}
    stats = {"hit": 0, "miss": 0}
    lib = None
    for m in months:
        ms = month_sig(m)
        f = None
        for name, v in lab.items():
            try:
                ck = hashlib.sha256(json.dumps([code_sig(), mod_sig(v["module"]), v["module"], v.get("window"),
                                                v.get("min_adv"), name, m, ms], default=str).encode()).hexdigest()
            except OSError as e:     # missing module file: the reference raises inside LabStrategy too
                ck = None
            cf = cache_dir / f"{ck}.json" if ck else None
            if cf is not None and cf.exists():
                rec = json.loads(cf.read_text()); stats["hit"] += 1
            else:
                stats["miss"] += 1
                if f is None:
                    lib = lib or __import__("mcf.research.arena.data", fromlist=["_lib"])._lib()
                    f = lib.load_month(m, context=True)
                    f["symbol"] = f["symbol"].astype(str)
                try:
                    rec = {"hits": _hits(f, name, v)}
                except Exception as e:  # noqa: BLE001
                    rec = {"error": type(e).__name__}
                if cf is not None:
                    cf.write_text(json.dumps(rec))
            if "error" in rec:
                skipped.append(f"{name} ({rec['error']})")
                continue
            for s, d in rec["hits"]:
                k = key_of.get((s, d))
                if k is not None:
                    out[name].add(k)
    return {k: np.array(sorted(v), np.int64) for k, v in out.items()}, sorted(set(skipped)), stats
