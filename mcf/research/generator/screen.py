"""Setup Generator quick screen: generate random specs, score them on the open history, pick the best N per day.

Trades: the FIRST qualifying 5-minute bar per symbol-day inside the window (bar close lo <= tod <= hi, as the YAML
`window` binds LabStrategy), production-cost R (generator.data). Day-clustered statistics (trades on one day are
correlated: se = sqrt(sum_d (S_d - n_d mu)^2) / n). Random baseline: the same-date same-minute universe mean of the
same side x geometry; excess = r - baseline.

Quality score (fixed before the first run, 2026-10-19; the account is for exploration and the owner set NO promotion
rules for GEN setups, so this only orders candidates):
  tier 1 = train AND valid expectancy > 0 AND 1..40 trades/day universe-wide (enough to collect data, selective
           enough to be a setup rather than a market-wide regime bet; 80 slots, 16 per setup)
  score  = min(day-clustered t train, t valid) + 0.5 [expectancy > 0 in up AND down sessions]
           + 0.25 [excess over random > 0 on train AND valid] - 1 [< 1 trade/day]
  ranked by (tier 1, score); a candidate needs >= 30 train and >= 15 valid trades and <= 100 trades/day to be ranked.
Overlap: a pick is skipped when its symbol-day trades overlap > 60% (|A and B| / min(|A|, |B|)) with an enabled
setup of any account (lab modules evaluated on sample months) or with another GEN setup (on the full history).
Every spec scored is counted (n_tried) and its key goes to the registry.
Speed (ACCEL-K12, owner 2026-12-24): evaluate() finds the first qualifying row per symbol-day in one compiled pass
(spec_first_idx, exact same rows as first_rows(spec_mask_idx), which stays as the test oracle) over cached window row
lists (memory-guarded, see _base_rows). Educational only - not financial advice.
"""
from __future__ import annotations

import ast
import os
import time
from pathlib import Path

import numba
import numpy as np
import pandas as pd

from . import tradability as T
from .expect import recent_stats
from .spec import CONTEXT, IND, QUANT_HI, QUANT_LO, WINDOWS, Spec, family_sig, random_spec, valid

ROOT = Path(__file__).resolve().parents[3]
MIN_TRAIN, MIN_VALID = 30, 15
MIN_PER_DAY, MAX_PER_DAY_TIER1, MAX_PER_DAY = 1.0, 40.0, 100.0
OVERLAP_MAX = 0.60
_P = None          # the Panel, shared with forked workers (copy-on-write)


# ------------------------------------------------------------------------------------------------ thresholds
def quantile_table(P, names=None, seed: int = 0, n: int = 400_000) -> dict:
    """indicator -> {q: value} from a fixed random sample of TRAIN rows (thresholds are never fit on valid)."""
    rng = np.random.default_rng(seed)
    tr = np.flatnonzero(P.split == 0)
    pick = np.sort(rng.choice(tr, size=min(n, len(tr)), replace=False))
    out = {}
    for k in (names or [k for k in IND if k in P.a]):
        v = P.a[k][pick].astype(np.float64)
        v = v[np.isfinite(v)]
        if len(v) < 1000:
            continue
        qs = np.quantile(v, QUANT_LO + QUANT_HI)
        out[k] = {q: float(x) for q, x in zip(QUANT_LO + QUANT_HI, qs)}
    return out


# ------------------------------------------------------------------------------------------------ evaluation
def _cmp(a, op, v):
    with np.errstate(invalid="ignore"):
        if op == "<=":
            return a <= v
        if op == "<":
            return a < v
        if op == ">=":
            return a >= v
        if op == ">":
            return a > v
        return a == v


def spec_mask_idx(P, spec: Spec) -> np.ndarray:
    """Row indices where every condition holds (ascending)."""
    lo, hi = WINDOWS[spec.window]
    tod = P.a["tod"]
    ctx = [c for c in spec.conds if c[0] in CONTEXT]
    m = (tod >= lo) & (tod <= hi) & (P.a["adv20"] >= spec.min_adv)
    for c in ctx:
        m &= _cmp(P.a[c[0]], c[1], np.float16(c[2]))
    idx = np.flatnonzero(m)
    for c in spec.conds:
        if c[0] in CONTEXT:
            continue
        idx = idx[_cmp(P.a[c[0]][idx].astype(np.float32), c[1], np.float32(np.float16(c[2])))]
        if not len(idx):
            break
    return idx


# Memory guard (ACCEL-K12, owner 2026-12-24): the window row lists cost up to ~0.8-0.9 GB on the full panel. A list
# is cached only while the total stays under MCF_GEN_FAST_MAX_MB (default 1500) and the machine keeps at least
# MCF_GEN_FAST_MIN_FREE_MB (default 1024) available after it; otherwise that spec uses the old path (identical
# result, just slower). MCF_GEN_FAST_SCREEN=0 switches the fast path off entirely.
def _env_mb(name: str, default: float) -> float:
    try:
        return float(os.environ.get(name, default)) * 1e6
    except ValueError:
        return default * 1e6


def _mem_available() -> float | None:
    """Bytes still available to this process: min of /proc/meminfo MemAvailable and the cgroup v2 limit headroom."""
    vals = []
    try:
        for line in Path("/proc/meminfo").read_text().splitlines():
            if line.startswith("MemAvailable:"):
                vals.append(float(line.split()[1]) * 1024)
                break
    except OSError:
        pass
    try:
        mx = Path("/sys/fs/cgroup/memory.max").read_text().strip()
        if mx != "max":
            vals.append(float(mx) - float(Path("/sys/fs/cgroup/memory.current").read_text().strip()))
    except (OSError, ValueError):
        pass
    return min(vals) if vals else None


def fast_screen_enabled() -> bool:
    return os.environ.get("MCF_GEN_FAST_SCREEN", "1").strip().lower() not in ("0", "false", "no", "off")


def _base_rows(P, window: str, min_adv: float) -> np.ndarray | None:
    """Rows inside a window with adv20 >= min_adv, cached on the panel (built once; shared with forked workers).
    None when the memory guard refuses a new list (the caller then uses the old path)."""
    c = P.__dict__.setdefault("_winidx", {})
    k = (window, float(min_adv))
    if k not in c:
        if not fast_screen_enabled() or P.__dict__.get("_winidx_off"):
            return None
        lo, hi = WINDOWS[window]
        tod = P.a["tod"]
        m = (tod >= lo) & (tod <= hi) & (P.a["adv20"] >= min_adv)
        need = int(m.sum()) * (4 if P.n < 2**31 else 8)
        used = sum(v.nbytes for v in c.values())
        avail = _mem_available()
        if (used + need > _env_mb("MCF_GEN_FAST_MAX_MB", 1500)
                or (avail is not None and avail - need < _env_mb("MCF_GEN_FAST_MIN_FREE_MB", 1024))):
            P.__dict__["_winidx_off"] = True        # stop trying for this panel; cached lists stay in use
            P.__dict__["_winidx_refused"] = P.__dict__.get("_winidx_refused", 0) + 1
            return None
        c[k] = np.flatnonzero(m).astype(np.int32 if P.n < 2**31 else np.int64)   # 28 window x floor lists: int32 halves memory
    return c[k]


_F16 = np.arange(65536, dtype=np.uint16).view(np.float16).astype(np.float32)   # exact float16 -> float32
_OPS = {"<=": 0, "<": 1, ">=": 2, ">": 3, "==": 4}


@numba.njit(cache=True)
def _pass(v, op, th):
    if op == 0:
        return v <= th
    if op == 1:
        return v < th
    if op == 2:
        return v >= th
    if op == 3:
        return v > th
    return v == th


@numba.njit(cache=True)
def _first_hits(base, sd, cols, ops, ths, lut):
    """First row of each symbol-day (ascending) where every condition holds; NaN fails every comparison."""
    out = np.empty(base.shape[0], np.int64)
    m = 0
    skip_sd = -1
    for q in range(base.shape[0]):
        i = base[q]
        s = sd[i]
        if s == skip_sd:
            continue
        ok = True
        for c in range(len(cols)):
            if not _pass(lut[cols[c][i]], ops[c], ths[c]):
                ok = False
                break
        if ok:
            out[m] = i
            m += 1
            skip_sd = s
    return out[:m]


def spec_first_idx(P, spec: Spec) -> np.ndarray:
    """= first_rows(P.sd, spec_mask_idx(P, spec)), in one compiled pass (computestack K1; identical result: the
    float16 values and thresholds are compared as exact float32, as spec_mask_idx does)."""
    if any(P.a[c[0]].dtype != np.float16 for c in spec.conds):
        return first_rows(P.sd, spec_mask_idx(P, spec))
    base = _base_rows(P, spec.window, spec.min_adv)
    if base is None:                                   # memory guard / switched off: the old path
        return first_rows(P.sd, spec_mask_idx(P, spec))
    cs = [c for c in spec.conds if c[0] in CONTEXT] + [c for c in spec.conds if c[0] not in CONTEXT]
    cols = tuple(P.a[c[0]].view(np.uint16) for c in cs)
    ops = np.array([_OPS[c[1]] for c in cs], np.int64)
    ths = np.array([np.float32(np.float16(c[2])) for c in cs], np.float32)
    return _first_hits(base, P.sd, cols, ops, ths, _F16)


def first_rows(sd: np.ndarray, idx: np.ndarray) -> np.ndarray:
    if not len(idx):
        return idx
    s = sd[idx]
    return idx[np.r_[True, s[1:] != s[:-1]]]


def _dstats(r, day):
    n = len(r)
    if n == 0:
        return {"n": 0, "exp_r": None, "t": None, "win": None, "days": 0}
    mu = float(r.mean())
    u, inv = np.unique(day, return_inverse=True)
    S = np.bincount(inv, r)
    N = np.bincount(inv)
    se = float(np.sqrt(((S - N * mu) ** 2).sum()) / n)
    return {"n": int(n), "exp_r": round(mu, 4), "t": round(mu / se, 2) if se > 0 else None,
            "win": round(float((r > 0).mean()), 3), "days": int(len(u))}


def _trades(P, spec: Spec, trad: bool = False):
    """(rows, R, all first-signal rows, mask info). trad=False: the screen's trades, unchanged. trad=True (WK-06, report
    only): the TRAD1 tradability mask drops the first signals Live would refuse and R is on the LR8 basis."""
    out = f"{spec.side}_{spec.geom}"
    idx = spec_first_idx(P, spec)
    r = P.a["r_" + out][idx].astype(np.float64)
    ok = np.isfinite(r)
    idx, r = idx[ok], r[ok]
    if not trad:
        return idx, r, idx, None
    kept, r8, info = T.apply(P, spec.side, spec.geom, idx, r)
    return kept, r8, idx, info


def evaluate(P, spec: Spec, keep_keys: bool = False, trad: bool = False) -> dict:
    out = f"{spec.side}_{spec.geom}"
    idx, r, raw, tinfo = _trades(P, spec, trad)
    day = P.day[idx]
    sp = P.split[idx]
    res = {"key": spec.key()}
    for k, lab in ((0, "train"), (1, "valid")):
        res[lab] = _dstats(r[sp == k], day[sp == k])
    res["all"] = _dstats(r, day)
    reg = P.day_regime[day]
    for k, lab in ((2, "exp_up"), (0, "exp_down"), (1, "exp_flat")):
        res[lab] = round(float(r[reg == k].mean()), 4) if (reg == k).sum() >= 10 else None
    c = P.control(out, idx)
    x = (P.a["r_" + out][idx].astype(np.float64) if trad else r) - c    # excess stays on the engine-cost basis
    for k, lab in ((0, "excess_train"), (1, "excess_valid")):
        sel = (sp == k) & np.isfinite(x)
        res[lab] = round(float(x[sel].mean()), 4) if sel.sum() else None
    res["per_day"] = round(len(r) / max(1, P.n_days), 3)
    res["per_day_valid"] = round(int((sp == 1).sum()) / max(1, P.n_days_split[1]), 3)
    res.update(recent_stats(P, day))   # GX5: median day over the last 60 sessions (expected live trades/day)
    tr, va = res["train"], res["valid"]
    tier1 = bool((tr["exp_r"] or -1) > 0 and (va["exp_r"] or -1) > 0
                 and MIN_PER_DAY <= res["per_day"] <= MAX_PER_DAY_TIER1)
    if (tr["n"] < MIN_TRAIN or va["n"] < MIN_VALID or tr["t"] is None or va["t"] is None
            or res["per_day"] > MAX_PER_DAY):
        score = None
    else:
        score = (min(max(tr["t"], -5), max(va["t"], -5))
                 + 0.5 * bool((res["exp_up"] or -1) > 0 and (res["exp_down"] or -1) > 0)
                 + 0.25 * bool((res["excess_train"] or -1) > 0 and (res["excess_valid"] or -1) > 0)
                 - 1.0 * (res["per_day"] < MIN_PER_DAY))
    res["tier1"] = tier1
    res["score"] = None if score is None else round(float(score), 3)
    if trad:
        res["trad"] = tinfo
    if keep_keys:
        res["_keys"] = np.unique(P.sd[raw])     # overlap rule: always on the unmasked signal symbol-days
    return res


def robust_stats(P, spec: Spec, trad: bool = False) -> dict:
    """HK-0102 (GW6 P2): REPORT ONLY - never used by rank() / pick(). Per pick, on the same 2-year-screen trades as
    evaluate() (first qualifying bar per symbol-day, costs in, whole open history: train + valid): best-day share of total
    R, avg R w/o best day, avg R w/o top 2 days and the day-clustered t (mcf/analytics/robust.py: t of the per-session
    mean R). Source label: 2-year screen (not a tested edge)."""
    from ...analytics import robust as RB

    idx, r, _, _ = _trades(P, spec, trad)
    res = {"source": "2-year screen" + (" (TRAD1 mask, LR8 basis)" if trad else ""), "n": int(len(r)), "days": 0, "best_day_share": None, "avg_r_wo_best_day": None,
           "avg_r_wo_top2_days": None, "day_t": None}
    if not len(r):
        return res
    u, inv = np.unique(P.day[idx], return_inverse=True)
    tot = np.bincount(inv, r, minlength=len(u))
    cnt = np.bincount(inv, minlength=len(u))
    days = {str(d): [int(c), float(t)] for d, c, t in zip(u, cnt, tot)}
    total = float(r.sum())
    rd = lambda v, k=4: None if v is None else round(float(v), k)
    res.update({"days": int(len(u)),
                "best_day_share": rd(float(tot.max()) / total, 3) if total > 0 else None,
                "avg_r_wo_best_day": rd(RB.wo_top_days(days, 1)),
                "avg_r_wo_top2_days": rd(RB.wo_top_days(days, 2)),
                "day_t": rd(RB.day_t_daily(days), 2)})
    return res


def _worker(args):
    specs = args
    return [evaluate(_P, s) for s in specs]


def _worker_trad(args):
    return [evaluate(_P, s, trad=True) for s in args]


def generate(qtab: dict, n: int, seed: int, seen_keys: set, avoid_fams: set, log=print) -> tuple[list[Spec], dict]:
    """n new valid specs, none with a key in seen_keys or a family in avoid_fams. Deterministic for a seed."""
    rng = np.random.default_rng(seed)
    out, keys = [], set()
    rej = {"invalid": 0, "seen": 0, "tried_family": 0, "dup": 0}
    tries = 0
    while len(out) < n and tries < n * 50:
        tries += 1
        s = random_spec(rng, qtab)
        ok, _ = valid(s)
        if not ok:
            rej["invalid"] += 1
            continue
        k = s.key()
        if k in seen_keys:
            rej["seen"] += 1
            continue
        if k in keys:
            rej["dup"] += 1
            continue
        if s.family() in avoid_fams:
            rej["tried_family"] += 1
            continue
        keys.add(k)
        out.append(s)
    return out, rej


def screen(P, specs: list[Spec], workers: int = 4, log=print, trad: bool = False) -> list[dict]:
    global _P
    _P = P
    for o in {f"{s.side}_{s.geom}" for s in specs}:      # build the random baselines once, before forking
        P.control(o, np.empty(0, np.int64))
    for w, a in {(s.window, float(s.min_adv)) for s in specs}:   # window row caches too (K1), shared after fork
        _base_rows(P, w, a)
    if P.__dict__.get("_winidx_refused"):
        log("screen: memory guard - fast path off for some windows (old path, identical result, slower)")
    t0 = time.time()
    chunks = [specs[i:i + 50] for i in range(0, len(specs), 50)]
    res = []
    if workers > 1 and len(chunks) > 1:
        from multiprocessing import get_context

        with get_context("fork").Pool(workers) as pool:
            for i, r in enumerate(pool.imap(_worker_trad if trad else _worker, chunks)):
                res += r
                if i % 10 == 0:
                    log(f"screen: {len(res)}/{len(specs)} specs ({time.time() - t0:.0f}s)")
    else:
        for c in chunks:
            res += (_worker_trad if trad else _worker)(c)
    return res


# ------------------------------------------------------------------------------------------------ prior research
def tried_families() -> set:
    """Family signatures of arena-style modules already in research/ (SIDE, WINDOW, CONDS literals), incl. GEN."""
    fams = set()
    for p in (ROOT / "research").rglob("*.py"):
        try:
            if p.stat().st_size > 200_000:
                continue
            src = p.read_text(errors="ignore")
        except OSError:
            continue
        if "CONDS = [" not in src or "SIDE = " not in src:
            continue
        try:
            tree = ast.parse(src)
            v = {}
            for node in tree.body:
                if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
                    if node.targets[0].id in ("SIDE", "WINDOW", "CONDS"):
                        v[node.targets[0].id] = ast.literal_eval(node.value)
            if {"SIDE", "WINDOW", "CONDS"} <= set(v):
                fams.add(family_sig([(c[0], c[1]) for c in v["CONDS"]], v["SIDE"], v["WINDOW"]))
        except Exception:
            continue
    return fams


# ------------------------------------------------------------------------------------------------ overlap
def existing_keys(P, months=("2025-06", "2026-03"), log=print, accounts=("primary", "testing", "testing2", "gen", "livelab", "explore1", "testingd", "testinge", "testingf"),
                  exclude_prefix="GEN-") -> tuple[dict, list]:
    """Enabled lab setups of every account -> set of panel symbol-day ids where they would trade (first qualifying
    bar, its window and liquidity floor), on sample months. Non-lab setups and modules that fail are listed."""
    import yaml

    from ...strategies.setups import LabStrategy

    specs = {}
    base = yaml.safe_load((ROOT / "config/default.yaml").read_text())["strategies"]
    for acct in accounts:
        st = dict(base) if acct == "primary" else {}
        f = ROOT / "config" / f"account_{acct}.yaml"
        if acct != "primary":
            if not f.exists():
                continue
            st = (yaml.safe_load(f.read_text()) or {}).get("strategies") or {}
        for k, v in st.items():
            if isinstance(v, dict) and v.get("enabled") and not k.startswith(exclude_prefix):
                specs.setdefault(k, v)
    lab = {k: v for k, v in specs.items() if v.get("type") == "lab"}
    skipped = sorted(set(specs) - set(lab))
    key_of = {}
    lib = __import__("mcf.research.arena.data", fromlist=["_lib"])._lib()
    # map (symbol, date) -> panel sd id
    first = np.flatnonzero(np.r_[True, P.sd[1:] != P.sd[:-1]])
    sym = P.sym_names[P.sym_codes[first]]
    dates = P.days[P.day[first]]
    for s, d, k in zip(sym, dates, P.sd[first]):
        key_of[(s, d)] = int(k)
    out = {k: set() for k in lab}
    for m in months:
        f = lib.load_month(m, context=True)
        f["symbol"] = f["symbol"].astype(str)
        for name, v in lab.items():
            try:
                st = LabStrategy(name, v["module"], window=v.get("window"))
                g = f[f["adv20"].to_numpy(float) >= float(v.get("min_adv") or 0)]
                if st.symbols is not None:
                    g = g[g["symbol"].isin(st.symbols)]
                g = g.reset_index(drop=True)
                lo, hi = v.get("window") or (950, 1500)
                tod = g["tod"].to_numpy()
                msk = np.asarray(st.mod.mask(g), bool) & (tod >= max(950, lo)) & (tod <= min(1500, hi))
                hit = g.loc[msk, ["symbol", "date"]].drop_duplicates()
                for s, d in zip(hit["symbol"], hit["date"].astype(str)):
                    k = key_of.get((s, d))
                    if k is not None:
                        out[name].add(k)
            except Exception as e:      # noqa: BLE001 - a module that cannot run on the frames is reported, not fatal
                skipped.append(f"{name} ({type(e).__name__})")
        log(f"overlap: existing setups on {m} done")
    return {k: np.array(sorted(v), np.int64) for k, v in out.items()}, sorted(set(skipped))


def overlap(a: np.ndarray, b: np.ndarray) -> float:
    if not len(a) or not len(b):
        return 0.0
    return len(np.intersect1d(a, b, assume_unique=True)) / min(len(a), len(b))


def rank(results: list[dict]) -> list[dict]:
    r = [x for x in results if x.get("score") is not None]
    return sorted(r, key=lambda x: (x["tier1"], x["score"], x["all"]["n"]), reverse=True)


def pick(P, specs_by_key: dict, ranked: list[dict], n: int, existing: dict, prior_gen: dict, months_mask=None,
         log=print, min_long: int = 0, trad: bool = False) -> list[dict]:
    """Greedy best-first with the overlap rule. existing keys are on sample months only: compare there.
    min_long (owner 2026-10-27: '10 total setups daily, 5 or more being LONGs'): the best long specs are taken first
    until min_long longs are picked, then the rest of the n fill best-first from everything (same tier, ranking and
    overlap rules for both passes)."""
    picks = []
    if min_long:
        longs = [r for r in ranked if specs_by_key[r["key"]].side == "long"]
        _pick_pass(P, specs_by_key, longs, min(min_long, n), existing, prior_gen, months_mask, picks, trad)
        if len(picks) < min(min_long, n):
            log(f"only {len(picks)} long picks qualified (wanted {min_long})")
    done = {p["name_tmp"] for p in picks}
    return _pick_pass(P, specs_by_key, [r for r in ranked if r["key"] not in done], n, existing, prior_gen,
                      months_mask, picks, trad)


def _pick_pass(P, specs_by_key, ranked, n, existing, prior_gen, months_mask, picks, trad=False):
    for r in ranked:
        if len(picks) >= n:
            break
        s = specs_by_key[r["key"]]
        full = evaluate(P, s, keep_keys=True, trad=True) if trad else evaluate(P, s, keep_keys=True)
        keys = full.pop("_keys")
        sub = keys[months_mask[keys]] if months_mask is not None else keys
        worst, with_ = 0.0, None
        for name, k in existing.items():
            o = overlap(sub, k)
            if o > worst:
                worst, with_ = o, name
        for name, k in list(prior_gen.items()) + [(p["name_tmp"], p["_keys"]) for p in picks]:
            o = overlap(keys, k)
            if o > worst:
                worst, with_ = o, name
        if worst > OVERLAP_MAX:
            r["skipped_overlap"] = [with_, round(worst, 3)]
            continue
        full.update({"name_tmp": r["key"], "_keys": keys, "max_overlap": round(worst, 3), "overlap_with": with_})
        picks.append(full)
    return picks


def default_workers() -> int:
    return max(1, min(4, (os.cpu_count() or 2)))
