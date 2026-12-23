"""K5 draft: exact incremental panel build = per-month cache of data.build_month (nightlye2e part 3).
Educational only - not financial advice. Engine: 2-year screen panel (open months only; build_month refuses locked).
Key = sha256(source of every mcf/**/*.py + research/history2y/lib.py, month, panel names, (name, size, mtime_ns) of the
month's frame files + context file + headtail + earnings + daily). A changed key rebuilds that month only."""
import hashlib, json, os
from pathlib import Path
import numpy as np

_CS = {}


def code_sig(root: Path) -> str:
    root = Path(root)
    if root not in _CS:
        h = hashlib.sha256()
        for p in sorted((root / "mcf").rglob("*.py")) + [root / "research/history2y/lib.py"]:
            h.update(str(p.relative_to(root)).encode()); h.update(p.read_bytes())
        _CS[root] = h.hexdigest()
    return _CS[root]


def src_files(root: Path, month: str, data_dir=None):
    d = Path(data_dir) if data_dir else root / "research/history2y/data"
    fs = sorted((d / "frames" / f"month={month}").glob("*")) + [d / "context" / f"month={month}.parquet", d / "daily.parquet",
         root / "research/bdi/cwt/test_b/data/headtail.parquet", root / "research/bdi/earnings/data/earnings_yf.parquet"]
    return fs


def month_key(root, month, names, data_dir=None) -> str:
    st = []
    for p in src_files(Path(root), month, data_dir):
        try:
            s = p.stat(); st.append((str(p), s.st_size, s.st_mtime_ns))
        except FileNotFoundError:
            st.append((str(p), None, None))
    return hashlib.sha256(json.dumps([code_sig(root), month, list(names), st]).encode()).hexdigest()


def get_month(month, cache_dir, root, build, names, data_dir=None):
    """(dict, hit) for one month; build(month) on a miss, then stored (old entries of the month removed)."""
    cache_dir = Path(cache_dir); cache_dir.mkdir(parents=True, exist_ok=True)
    k = month_key(root, month, names, data_dir)
    f = cache_dir / f"{month}-{k[:24]}.npz"
    if f.exists():
        z = np.load(f, allow_pickle=False)
        res = {n: z[n] for n in z.files}
        res["sym_names"] = np.asarray(res["sym_names"].tolist(), dtype=object)
        return res, True
    res = build(month)
    for old in cache_dir.glob(f"{month}-*.npz"):
        old.unlink()
    tmp = cache_dir / f".{month}-{k[:24]}.tmp.npz"
    np.savez(tmp, **{n: (np.asarray(v, dtype=str) if n == "sym_names" else v) for n, v in res.items()})
    os.replace(tmp, f)
    return res, False


def has_month(month, cache_dir, root, names, data_dir=None) -> bool:
    k = month_key(root, month, names, data_dir)
    return (Path(cache_dir) / f"{month}-{k[:24]}.npz").exists()
