"""(4) Persistent existing_keys cache with DYNAMIC dependency recording (computestack r2). Educational only - not
financial advice.

Each (setup, month) entry stores the hits (symbol, date) AND the sha256 of every file the setup's module touched while
it ran: the module's whole folder (all files), every research file opened (Python audit hook 'open') and every research
module imported (its source file). Before an entry is computed, research modules (not mcf) are dropped from
sys.modules so their import-time reads are seen again. A lookup is a hit only if every recorded file still has the same
hash; mcf/*.py + history2y/lib.py (code_sig) and the month's frame files (month_sig) are in the key, as in r1.
Static guard: a quoted data-file name in the module or its imported research sources (.parquet .csv .json .npz .npy
.pkl .feather .txt .yaml) that was never seen by the hook is recorded as an unresolved literal and that entry is NOT
cached (pyarrow/C readers bypass the audit hook)."""
import hashlib, json, os, re, sys
from pathlib import Path
import numpy as np
import yaml

ACCOUNTS = ("primary", "testing", "testing2", "gen", "livelab", "explore1", "testingd", "testinge", "testingf")
_REC = {"on": False, "open": set()}


def _hook(ev, args):
    if _REC["on"] and ev == "open" and args and isinstance(args[0], (str, bytes, os.PathLike)):
        try:
            _REC["open"].add(os.path.realpath(os.fsdecode(args[0])))
        except Exception:
            pass


sys.addaudithook(_hook)


def lab_specs(root):
    specs = {}
    base = yaml.safe_load((root / "config/default.yaml").read_text())["strategies"]
    for acct in ACCOUNTS:
        st = dict(base) if acct == "primary" else {}
        f = root / "config" / f"account_{acct}.yaml"
        if acct != "primary":
            if not f.exists():
                continue
            st = (yaml.safe_load(f.read_text()) or {}).get("strategies") or {}
        for k, v in st.items():
            if isinstance(v, dict) and v.get("enabled") and not k.startswith("GEN-"):
                specs.setdefault(k, v)
    return specs, {k: v for k, v in specs.items() if v.get("type") == "lab"}


def key_of(P):
    first = np.flatnonzero(np.r_[True, P.sd[1:] != P.sd[:-1]])
    sym = P.sym_names[P.sym_codes[first]]
    dates = P.days[P.day[first]]
    return {(s, d): int(k) for s, d, k in zip(sym, dates, P.sd[first])}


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


def reference(P, months, root):
    """= screen.existing_keys (code branch) for this tree; files are the root's."""
    specs, lab = lab_specs(root)
    skipped = sorted(set(specs) - set(lab))
    lib = __import__("mcf.research.arena.data", fromlist=["_lib"])._lib()
    ko = key_of(P)
    out = {k: set() for k in lab}
    for m in months:
        f = lib.load_month(m, context=True)
        f["symbol"] = f["symbol"].astype(str)
        for name, v in lab.items():
            try:
                for s, d in _hits(f, name, v):
                    k = ko.get((s, d))
                    if k is not None:
                        out[name].add(k)
            except Exception as e:  # noqa: BLE001
                skipped.append(f"{name} ({type(e).__name__})")
    return {k: np.array(sorted(v), np.int64) for k, v in out.items()}, sorted(set(skipped))


_SIG = {}


def code_sig(root):
    if root not in _SIG:
        h = hashlib.sha256()
        for p in sorted((root / "mcf").rglob("*.py")) + [root / "research/history2y/lib.py"]:
            h.update(str(p.relative_to(root)).encode()); h.update(p.read_bytes())
        _SIG[root] = h.hexdigest()
    return _SIG[root]


def month_sig(root, m):
    d = root / "research/history2y/data"
    fs = sorted((d / "frames" / f"month={m}").glob("*")) + [d / "context" / f"month={m}.parquet"]
    return hashlib.sha256(json.dumps([(p.name, p.stat().st_size, p.stat().st_mtime_ns) for p in fs]).encode()).hexdigest()


def _fhash(p):
    try:
        return hashlib.sha256(Path(p).read_bytes()).hexdigest()
    except OSError:
        return None


DATA_EXT = r"\.(?:parquet|csv|json|npz|npy|pkl|feather|txt|yaml|yml)"


def _literals(src):
    return set(re.findall(r"[\"']([^\"'\n]*?" + DATA_EXT + r")[\"']", src))


def _purge(root):
    r = str((root / "research").resolve())
    for k, m in list(sys.modules.items()):
        f = getattr(m, "__file__", None)
        if f and os.path.realpath(f).startswith(r):
            del sys.modules[k]


def _compute(f, name, v, root):
    rr = str(root.resolve())
    data_dir = str((root / "research/history2y/data").resolve())
    mcf_dir = str((root / "mcf").resolve())
    _purge(root)
    before = set(sys.modules)
    _REC["open"] = set(); _REC["on"] = True
    try:
        rec = {"hits": _hits(f, name, v)}
    except Exception as e:  # noqa: BLE001
        rec = {"error": type(e).__name__}
    finally:
        _REC["on"] = False
    files = set()
    executed = {str((root / v["module"]).resolve())}
    for p in _REC["open"]:
        if p.startswith(rr) and not p.startswith(data_dir) and not p.startswith(mcf_dir) and "__pycache__" not in p:
            files.add(p)
    for k in set(sys.modules) - before:
        fl = getattr(sys.modules[k], "__file__", None)
        if fl:
            fl = os.path.realpath(fl)
            if fl.startswith(rr) and not fl.startswith(mcf_dir):
                files.add(fl); executed.add(fl)
    mp = (root / v["module"]).resolve()
    if mp.parent.is_dir():
        files |= {str(q.resolve()) for q in mp.parent.iterdir() if q.is_file()}
    # static guard: data-file literals in the module + imported research sources must have been seen
    seen_names = {Path(x).name for x in files}
    unresolved = []
    for src in sorted(executed):      # only code that ran (module + research modules it imported)
        try:
            for lit in _literals(Path(src).read_text(errors="ignore")):
                if Path(lit).name not in seen_names:
                    unresolved.append(lit)
        except OSError:
            pass
    rec["deps"] = {os.path.relpath(x, rr): _fhash(x) for x in sorted(files)}
    rec["unresolved_literals"] = sorted(set(unresolved))
    rec["executed"] = [os.path.relpath(x, rr) for x in sorted(executed)]
    return rec


def cached(P, months, root, cache_dir):
    root = Path(root); cache_dir = Path(cache_dir); cache_dir.mkdir(parents=True, exist_ok=True)
    specs, lab = lab_specs(root)
    skipped = sorted(set(specs) - set(lab))
    ko = key_of(P)
    out = {k: set() for k in lab}
    st = {"hit": 0, "miss_new": 0, "miss_dep_changed": 0, "not_cacheable": 0, "missed": []}
    lib = None
    for m in months:
        ms = month_sig(root, m)
        f = None
        for name, v in lab.items():
            ck = hashlib.sha256(json.dumps([code_sig(root), ms, m, name, v], sort_keys=True, default=str).encode()).hexdigest()
            cf = cache_dir / f"{ck}.json"
            rec = None
            if cf.exists():
                r0 = json.loads(cf.read_text())
                if all(_fhash(root / p) == h for p, h in r0["deps"].items()):
                    rec = r0; st["hit"] += 1
                else:
                    st["miss_dep_changed"] += 1; st["missed"].append(f"{name}@{m}")
            else:
                st["miss_new"] += 1
            if rec is None:
                if f is None:
                    lib = lib or __import__("mcf.research.arena.data", fromlist=["_lib"])._lib()
                    f = lib.load_month(m, context=True)
                    f["symbol"] = f["symbol"].astype(str)
                rec = _compute(f, name, v, root)
                if rec["unresolved_literals"]:
                    st["not_cacheable"] += 1
                    if cf.exists():
                        cf.unlink()
                else:
                    cf.write_text(json.dumps(rec))
            if "error" in rec:
                skipped.append(f"{name} ({rec['error']})")
                continue
            for s, d in rec["hits"]:
                k = ko.get((s, d))
                if k is not None:
                    out[name].add(k)
    return {k: np.array(sorted(v), np.int64) for k, v in out.items()}, sorted(set(skipped)), st
