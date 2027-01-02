"""Kestrel-M v6 (KM-06): the automatic leak battery L1..L9 for a feature table built by v6_features.py.
Pre-registered in research/kestrel/runs/2027-01-02-KM-feature-library/PREREG.md section 3 (thresholds fixed there,
copied into THRESH below and never changed).

    python research/kestrel/model/v6_leaktests.py <features.parquet> <labels.parquet> <out.json>
           [registry.json] [--builder <journal dir> <bar cache dir>] [--tests L1,L6,...] [--label-start K2]
    python research/kestrel/model/v6_leaktests.py selftest        (synthetic frames; no journal or bar is read)

    import v6_leaktests as lt
    res = lt.run_battery(features, labels, registry)                           # frame mode: L1, L6, L7, L8
    res = lt.run_battery(None, None, None, builder=fn, raw=raw)                # builder mode: adds L2-L5, L9
    (fn = functools.partial(v6.build_from_raw, plugins=[plant]) for a planted fault; default = v6.build_from_raw)

Each test returns PASS / WARN / FAIL per column ("NA" = the test does not apply to the column); a column's result is
its worst. Checks that belong to the build and not to one column (cost basis of R, price basis, bar-cache manifest,
static scan, label frame, shuffled-outcome pipeline, teeth) are returned under "build" with the same statuses.
  L1 provenance + stamps      L2 source equality + basis      L3 cut-world rebuild (delete / perturb the future)
  L4 later-class perturbation L5 teeth (planted bar shift)    L6 missingness vs outcome
  L7 too-good screen          L8 per-input permutation        L9 shuffled-outcome rebuild
Each function can be called alone (l1_provenance, l2_sources, l3_cut_worlds, l4_perturb, l5_teeth, l6_missingness,
l7_too_good, l8_permutation, l9_shuffled_outcome).
The battery uses outcomes (R after LR8 costs; Live = paper fills, run 1) ONLY to test columns for leaks. A result
is about a column, never about a setup, and is never a live filter, gate, skip, cap or size (rule 26, STOP2).
Fence: sessions 2026-10-06..2026-12-24 only (asserted by the library at every load and rebuild).
Educational only - not financial advice. Research only: no orders, nothing on the trading path.
"""
from __future__ import annotations

import ast
import contextlib
import importlib.util
import io
import json
import math
import runpy
import sqlite3
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

HERE = Path(__file__).resolve().parent
sys.path.insert(0, ".")
sys.path.insert(0, str(HERE))
import train as v0train  # noqa: E402  (PLAN.md section 8 settings and folds; imported, never edited)
import v3_build_dataset as v3  # noqa: E402
import v6_features as v6  # noqa: E402

ET = v6.ET
REPO = HERE.parents[2]
META_STATIC = REPO / "research/kestrel/fable_review_1226/tools/meta_static.py"
RUN_DIR = REPO / "research/kestrel/runs/2027-01-02-KM-feature-library"

# the 14 registered thresholds (PREREG section 3)
THRESH = {"L2_ratio_lo": 0.8, "L2_ratio_hi": 1.25, "L5_min_changed_share": 0.50,
          "L6_gap_r": 0.25, "L6_holm_fail": 0.01, "L6_structural_share": 0.99, "L6_holm_warn": 0.05,
          "L7_size": 0.10, "L7_day_t": 4.0, "L7_holm_warn": 0.05,
          "L8_fail_drop": 0.05, "L8_warn_drop": 0.03, "L9_mean": 0.03, "L9_any": 0.05}
assert len(THRESH) == 14
L3_SESSIONS, L3_TIMES = (10, 25, 40, 55), ("10:30", "12:00", "14:00")
L3_PRICE_F, L3_VOL_F = 1.07, 3
L4_N, L4_SEED, L4_FILL_F = 2000, 6, 1.01
L5_CUT = (25, "12:00")
L6_MIN_SESSIONS, L6_MIN_CELL, L6_MIN_POOLED = 10, 2, 5
L7_MIN_LOTS, L7_PERM_DRAWS = 30, 200
L8_SEEDS, L9_SEEDS = (61, 62, 63, 64, 65), (91, 92, 93, 94, 95)
RANK = {"NA": 0, "PASS": 1, "WARN": 2, "WARN-path": 2, "FAIL": 3, "INVALID": 3}


# ------------------------------------------------------------------ small helpers
def _res(status, **detail):
    return {"status": status, **detail}


def _worst(statuses):
    s = [x for x in statuses if x]
    return max(s, key=lambda x: RANK.get(x, 0)) if s else "NA"


def _num(s: pd.Series) -> np.ndarray:
    return pd.to_numeric(s, errors="coerce").astype(float).values


def _cmp(a: pd.Series, b: pd.Series) -> dict:
    """Exact comparison of two aligned columns: values and missing mask (max abs diff must be 0.0)."""
    x, y = _num(a), _num(b)
    nx, ny = np.isnan(x), np.isnan(y)
    ne = ~((x == y) | (nx & ny))
    both = ~nx & ~ny
    mad = float(np.max(np.abs(x[both] - y[both]))) if both.any() else 0.0
    return {"n": int(len(x)), "n_diff": int(ne.sum()), "n_mask_diff": int((nx != ny).sum()), "max_abs_diff": mad}


def _tstat(x) -> tuple[float, float, int]:
    x = np.asarray([v for v in x if np.isfinite(v)], float)
    if len(x) < 3 or x.std(ddof=1) == 0:
        return (float(x.mean()) if len(x) else float("nan")), float("nan"), int(len(x))
    return float(x.mean()), float(x.mean() / (x.std(ddof=1) / math.sqrt(len(x)))), int(len(x))


def _p_two(t: float, n: int) -> float:
    return float("nan") if not np.isfinite(t) or n < 2 else float(2 * stats.t.sf(abs(t), n - 1))


def holm(p: dict) -> dict:
    """Holm step-down adjusted p values over the keys that have a finite p."""
    keys = sorted([k for k, v in p.items() if np.isfinite(v)], key=lambda k: p[k])
    out, m, run = {k: float("nan") for k in p}, len(keys), 0.0
    for i, k in enumerate(keys):
        run = max(run, min(1.0, (m - i) * p[k]))
        out[k] = run
    return out


def _robust(r: pd.Series, date: pd.Series) -> dict:
    """The one-big-day lines required beside any group R (rule 38): avg R, w/o best day, w/o top 2 days, best-day
    share of total R, day-clustered t."""
    g = pd.DataFrame({"r": r.values, "d": date.values}).dropna()
    if not len(g):
        return {"n": 0}
    by = g.groupby("d")["r"].agg(["sum", "count", "mean"]).sort_values("sum", ascending=False)
    tot, n = by["sum"].sum(), by["count"].sum()
    wo1, wo2 = by.iloc[1:], by.iloc[2:]
    return {"n": int(n), "avg_r": float(tot / n),
            "avg_r_wo_best_day": float(wo1["sum"].sum() / wo1["count"].sum()) if len(wo1) else float("nan"),
            "avg_r_wo_top2_days": float(wo2["sum"].sum() / wo2["count"].sum()) if len(wo2) else float("nan"),
            "best_day_share": float(by["sum"].iloc[0] / tot) if tot > 0 else float("nan"),
            "day_t": _tstat(by["mean"].values)[1], "sessions": int(len(by))}


def _frame(features: pd.DataFrame, labels: pd.DataFrame, registry: dict, ids: pd.DataFrame | None) -> pd.DataFrame:
    """One aligned frame: ids + feature columns + label columns (labels suffixed where a name collides)."""
    F = features.copy()
    if ids is not None:
        F = ids[[c for c in ids.columns if c == "lot_id" or c not in F.columns]].merge(F, on="lot_id", how="right")
    L = labels.copy()
    clash = [c for c in L.columns if c != "lot_id" and c in F.columns]
    L = L.rename(columns={c: f"__label__{c}" for c in clash})
    X = F.merge(L, on="lot_id", how="left")
    X.attrs["label_cols"] = [c for c in L.columns if c != "lot_id"]
    return X


def feature_cols(registry: dict, frame: pd.DataFrame | None = None) -> list[str]:
    return [c for c in registry["columns"] if frame is None or c in frame.columns]


# ------------------------------------------------------------------ L1 provenance + stamps
def l1_provenance(features, labels, registry, *, label_start="K2", requested=None, built=None, raw=None) -> dict:
    cols = feature_cols(registry)
    src = v6.check_sources(registry)
    req = list(requested) if requested is not None else cols
    cl = v6.check_label(req, registry, label_start)
    out = {"columns": {}, "build": {}}
    for c in cols:
        bad = list(src[c])
        if c in cl and cl[c] != "PASS":
            bad.append(cl[c])
        if c in registry.get("labels", []) or c in registry.get("audit", []):
            bad.append("a label / audit column registered as a feature")
        out["columns"][c] = _res("FAIL" if bad else "PASS", why=bad, known_at=registry["columns"][c]["known_at"],
                                 label_start=label_start)
    # the label frame against signal-time (and earlier) fields
    k01 = [c for c in cols if registry["columns"][c]["known_at"] in ("K0", "K1") and c in features.columns]
    lab_bad = {}
    F = features.set_index("lot_id")
    L = labels.set_index("lot_id").reindex(F.index)
    for lc in [c for c in L.columns]:
        hits = []
        if lc in registry["columns"]:
            hits.append(f"label column named like feature {lc}")
        if L[lc].dtype.kind in "fiub":
            for c in k01:
                d = _cmp(L[lc], F[c])
                if d["n"] and d["n_diff"] == 0:
                    hits.append(f"equal to signal-time field {c} on 100% of lots")
        if hits:
            lab_bad[lc] = hits
    out["build"]["L1_label_frame"] = _res("FAIL" if lab_bad else "PASS", why=lab_bad, label_columns=list(L.columns))
    # R re-derived with cost_r_lr8 on trades.meta by the v3 loader (a code path the library does not use)
    if raw is not None and raw.journals_dir and "r" in L.columns:
        T, _ = v3.load_trades(Path(raw.journals_dir))
        ref = T.set_index("lot_id")["r"].reindex(F.index)
        d = _cmp(L["r"], ref)
        out["build"]["L1_r_rederived"] = _res("FAIL" if d["n_diff"] >= 1 else "PASS", lots_differing=d["n_diff"],
                                              max_abs_diff=d["max_abs_diff"], lots=d["n"])
    else:
        out["build"]["L1_r_rederived"] = _res("NA", why="frame mode: no journals to re-derive R from")
    # census Q2 (builder mode): lots without a signals row; same setup / symbol / session in two accounts <= 2 min
    if built is not None:
        W = built.work
        g = W[["lot_id", "strategy", "symbol", "date", "acct", "entry_time"]].sort_values("entry_time")
        m = g.merge(g, on=["strategy", "symbol", "date"], suffixes=("", "_b"))
        m = m[(m["acct"] != m["acct_b"]) & ((m["entry_time"] - m["entry_time_b"]).abs() <= pd.Timedelta(minutes=2))]
        out["census"] = {"Q2_lots_without_signals_row": int(W["sig_missing"].sum()),
                         "Q2_two_account_lots_within_2min": int(m["lot_id"].nunique()),
                         "Q2_two_account_pairs": int(len(m) // 2)}
    return out


# ------------------------------------------------------------------ L2 source equality + basis
def _plain_signal_rows(journals_dir: str, last: str) -> dict:
    """A separate plain reader (no pandas, no library code): lot_id -> the signals row of its broker order."""
    out = {}
    for acct, br in v6.BRANCHES.items():
        p = Path(journals_dir) / ("journal.db" if br == "mcf-data" else f"{br}.db")
        con = sqlite3.connect(f"file:{p}?mode=ro", uri=True)
        sig = {}
        for boid, text, ref, stp, tgt, side in con.execute(
                "SELECT broker_order_id, info, ref_price, stop, target, side FROM signals WHERE run_id = 1 AND "
                "status = 'submitted' AND broker_order_id IS NOT NULL AND day <= ? ORDER BY id", (last,)):
            sig.setdefault(boid, (text, ref, stp, tgt, side))
        for tid, boid in con.execute("SELECT id, broker_order_id FROM trades WHERE run_id = 1 AND date <= ?", (last,)):
            if boid in sig:
                out[f"{acct}:{tid}"] = sig[boid]
        con.close()
    return out


def _plain_value(key: str, row) -> float:
    text, ref, stp, tgt, side = row
    nan = float("nan")
    if key.startswith("info."):
        try:
            d = json.JSONDecoder().raw_decode(str(text))[0]          # the JSON object itself, whatever follows it
        except ValueError:
            return nan
        v = d.get(key[5:]) if isinstance(d, dict) else None
        return nan if v is None else float(v)
    if key == "row.side":
        return float(side)
    if ref is None or stp is None:
        return nan
    if key == "row.stop_pct_dec":
        return abs(ref - stp) / ref * 100
    if key == "row.tgt_r_dec":
        return nan if tgt is None or ref == stp else abs(tgt - ref) / abs(ref - stp)
    if key == "row.log_price_dec":
        return math.log(max(ref, 0.5))
    raise KeyError(key)


def static_scan(roots) -> dict:
    """fable_review_1226/tools/meta_static.py, run as it is over `roots`; TRAP / CHECK lines parsed from its print."""
    buf, argv = io.StringIO(), sys.argv
    sys.argv = [str(META_STATIC)] + [str(r) for r in roots]
    try:
        with contextlib.redirect_stdout(buf):
            runpy.run_path(str(META_STATIC), run_name="__main__")
    finally:
        sys.argv = argv
    lines = [ln for ln in buf.getvalue().splitlines() if " | " in ln]
    return {"trap": [ln for ln in lines if ln.startswith("TRAP")], "check": [ln for ln in lines if ln.startswith("CHECK")],
            "summary": buf.getvalue().splitlines()[0] if buf.getvalue() else ""}


def import_check(scripts) -> list[str]:
    """Every absolute import of every script must resolve (catalogue B4: a helper that does not exist)."""
    bad = []
    for s in scripts:
        s = Path(s)
        try:
            tree = ast.parse(s.read_text())
        except (OSError, SyntaxError) as e:
            bad.append(f"{s}: unreadable ({type(e).__name__})")
            continue
        path = [str(s.parent), str(HERE), str(REPO)] + sys.path
        for node in ast.walk(tree):
            mods = []
            if isinstance(node, ast.Import):
                mods = [(a.name, None) for a in node.names]
            elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                mods = [(node.module, [a.name for a in node.names])]
            for mod, names in mods:
                old = list(sys.path)
                sys.path[:] = path
                try:
                    spec = importlib.util.find_spec(mod)
                except (ImportError, ValueError, AttributeError):
                    spec = None
                finally:
                    sys.path[:] = old
                if spec is None:
                    bad.append(f"{s.name}:{node.lineno}: cannot resolve module {mod}")
    return bad


def fill_bar_census(built, raw) -> dict:
    """Census Q1: lots whose fill (on the bar basis, after the repair) lies outside the range of the 5-minute bar
    that holds it. Own recount from the raw bars (merge on bar start <= fill < bar start + 5 min)."""
    W = built.work[["lot_id", "symbol", "date", "entry_time", "entry", "px_factor"]].copy()
    cur = pd.merge_asof(W.sort_values("entry_time"),
                        raw.m5[["symbol", "date", "timestamp", "low", "high"]].sort_values("timestamp"),
                        left_on="entry_time", right_on="timestamp", by=["symbol", "date"], direction="backward")
    inbar = (cur["entry_time"] - cur["timestamp"]) < pd.Timedelta(minutes=5)
    px = cur["entry"] / cur["px_factor"]
    lo, hi = cur["low"].astype(float), cur["high"].astype(float)
    out = inbar & ((px < lo) | (px > hi))
    ratio = (px / ((lo + hi) / 2)).where(inbar)
    return {"Q1_lots_with_a_bar": int(inbar.sum()), "Q1_fill_outside_own_bar": int(out.sum()),
            "ratio_outside_band": int(((ratio < THRESH["L2_ratio_lo"]) | (ratio > THRESH["L2_ratio_hi"])).sum()),
            "ratio_outside_lot_ids": cur.loc[(ratio < THRESH["L2_ratio_lo"]) | (ratio > THRESH["L2_ratio_hi"]), "lot_id"].tolist()[:50]}


def l2_sources(built, raw, *, scan_roots=None, scripts=None) -> dict:
    reg, F = built.registry, built.features.set_index("lot_id")
    out = {"columns": {}, "build": {}, "census": {}}
    # (a) quote fields against the signals row, plain reader
    rows = _plain_signal_rows(raw.journals_dir, raw.last) if raw.journals_dir else None
    for c, e in reg["columns"].items():
        qk = e.get("quote_key")
        if not qk:
            continue
        if rows is None:
            out["columns"][c] = _res("NA", why="no journal dir")
            continue
        ids_ = [i for i in F.index if i in rows]
        want = np.array([_plain_value(qk, rows[i]) for i in ids_], float)
        got = _num(F.loc[ids_, c])
        tol = 0.0 if qk.startswith("info.") or qk == "row.side" else 1e-12
        ne = ~((np.abs(got - want) <= tol * np.maximum(1.0, np.abs(want))) | (np.isnan(got) & np.isnan(want)))
        out["columns"][c] = _res("FAIL" if ne.any() else "PASS", quote_key=qk, lots_with_row=len(ids_),
                                 lots_differing=int(ne.sum()), mask_differing=int((np.isnan(got) != np.isnan(want)).sum()))
    # (b) fill price against its own 5-minute bar, after the repair
    cen = fill_bar_census(built, raw)
    unsettled = int(built.info.get("basis_unsettled", 0))
    bad = cen["ratio_outside_band"] + 0
    st = "FAIL" if (bad >= 1 or unsettled >= 1) else "PASS"
    out["build"]["L2_price_basis"] = _res(st, lots_ratio_outside=bad, lots_flagged_by_builder=unsettled,
                                          band=[THRESH["L2_ratio_lo"], THRESH["L2_ratio_hi"]],
                                          split_fix_lots=int(built.info.get("split_fix", 0)),
                                          example_lot_ids=cen.pop("ratio_outside_lot_ids"))
    for c, e in reg["columns"].items():
        if "bar_cache:basis_table" in e["sources"] or (e.get("fill_built") and e.get("m5_built")):
            prev = out["columns"].get(c, {}).get("status")
            if st == "FAIL" or prev is None:
                out["columns"][c] = _res(_worst([prev, st]), why="price basis: see build.L2_price_basis")
    out["census"].update(cen)
    # (c) bar-cache manifest
    man = dict(reg.get("manifest") or {})
    if raw.cache_dir:
        now = v6.bar_manifest(Path(raw.cache_dir))
        ok = now["match"] and man.get("match", False) and now["daily_sha256"] == man.get("daily_sha256") \
            and now["m5_sha256"] == man.get("m5_sha256")
        # the frames in memory must be the pinned cache too (row counts; a derived world inherits the manifest)
        ok = ok and len(raw.daily) == v6.PINNED_BARS["daily_rows"] and len(raw.m5) == v6.PINNED_BARS["m5_rows"] \
            and _frame_digest(raw) == _frame_digest(v6.Raw(trades=raw.trades, signals=raw.signals,
                                                           daily=pd.read_parquet(Path(raw.cache_dir) / "daily.parquet"),
                                                           m5=pd.read_parquet(Path(raw.cache_dir) / "m5.parquet"),
                                                           sessions=raw.sessions, px_table=raw.px_table))
        out["build"]["L2_manifest"] = _res("PASS" if ok else "FAIL", on_disk=now, pinned=v6.PINNED_BARS)
    else:
        out["build"]["L2_manifest"] = _res("FAIL" if not man.get("match") else "PASS", why="no cache dir on the raw",
                                           manifest=man)
    # (d) static parse-trap scan + import check over the run's scripts
    roots = [Path(r) for r in (scan_roots if scan_roots is not None else [RUN_DIR])]
    scr = [Path(s) for s in (scripts if scripts is not None else
                             [HERE / "v6_features.py", HERE / "v6_leaktests.py"] + sorted(RUN_DIR.glob("*.py")))]
    scan = static_scan([r for r in roots if r.exists()])
    imp = import_check(scr)
    out["build"]["L2_static_scan"] = _res("FAIL" if (scan["trap"] or imp) else "PASS", trap_lines=scan["trap"],
                                          check_lines=scan["check"], unresolved_imports=imp,
                                          roots=[str(r) for r in roots], scripts=[str(s) for s in scr])
    return out


def _frame_digest(raw) -> tuple:
    d, b = raw.daily, raw.m5
    return (len(d), len(b), float(d["close"].sum()), float(d["open"].sum()), int(d["volume"].sum()),
            float(b["close"].astype(float).sum()), int(b["volume"].sum()))


# ------------------------------------------------------------------ worlds
def _cut_ts(date: str, hhmm: str) -> pd.Timestamp:
    return pd.Timestamp(f"{date} {hhmm}", tz=ET)


def cut_points(sessions, which=L3_SESSIONS, times=L3_TIMES) -> list:
    return [(sessions[i - 1], t) for i in which if i <= len(sessions) for t in times]


def _meta_prefix(m):
    m = "" if m is None or (isinstance(m, float) and np.isnan(m)) else str(m)
    return m[:m.rfind("}") + 1] if "}" in m else m


def world_delete(raw, cut: pd.Timestamp):
    """World (a): every 5-minute bar not closed at the cut, every daily bar after the cut date (the cut date's own
    daily bar keeps its OPEN only), every trade entered and every signal stamped at or after the cut is deleted;
    lots still open at the cut lose their exit fields (and the exit tokens of trades.meta)."""
    d = cut.strftime("%Y-%m-%d")
    T = raw.trades[raw.trades["entry_time"] < cut].copy()
    opn = T["exit_time"].notna() & (T["exit_time"] >= cut)
    for c in ("exit", "pnl", "pnl_adj", "r_multiple", "mfe_r", "mae_r"):
        T.loc[opn, c] = np.nan
    T.loc[opn, "exit_reason"] = None
    T.loc[opn, "trade_meta"] = T.loc[opn, "trade_meta"].map(_meta_prefix)
    T.loc[opn, "exit_time"] = pd.NaT
    S = raw.signals[~(raw.signals["sig_ts"] >= cut)]
    B = raw.m5[(raw.m5["timestamp"] + pd.Timedelta(minutes=5)) <= cut]
    D = raw.daily[raw.daily["date"] <= d].copy()
    D["volume"] = D["volume"].astype(float)
    D.loc[D["date"] == d, ["high", "low", "close", "volume"]] = np.nan
    return raw.derive(trades=T.reset_index(drop=True), signals=S.reset_index(drop=True), m5=B, daily=D)


def world_perturb(raw, cut: pd.Timestamp, seed: int = 6):
    """World (b): the same future kept but rewritten - later prices x 1.07 (bars, and the later lots' and signals'
    own prices so a lot stays on its bar's basis), later volumes x 3, the R of every lot closed at or after the cut
    sign-flipped (pnl, pnl_adj, r_multiple), later lots' setups (hence families) shuffled."""
    d, f = cut.strftime("%Y-%m-%d"), L3_PRICE_F
    rng = np.random.default_rng(seed)
    T = raw.trades.copy()
    late = (T["entry_time"] >= cut).values
    for c in ("entry", "stop", "target"):
        T.loc[late, c] = T.loc[late, c] * f
    closes_late = (T["exit_time"].notna() & (T["exit_time"] >= cut)).values
    T.loc[closes_late, "exit"] = T.loc[closes_late, "exit"] * f
    for c in ("pnl", "pnl_adj", "r_multiple"):
        T.loc[closes_late, c] = -T.loc[closes_late, c]
    idx = np.flatnonzero(late)
    T.loc[T.index[idx], "strategy"] = T["strategy"].values[rng.permutation(idx)]
    S = raw.signals.copy()
    sl = (S["sig_ts"] >= cut).values
    for c in ("ref_price", "sig_stop", "sig_target"):
        S.loc[sl, c] = S.loc[sl, c] * f
    B = raw.m5.copy()
    bl = ((B["timestamp"] + pd.Timedelta(minutes=5)) > cut).values
    for c in ("open", "high", "low", "close", "vwap"):
        B.loc[bl, c] = (B.loc[bl, c].astype(float) * f).astype(B[c].dtype)
    B.loc[bl, "volume"] = B.loc[bl, "volume"] * L3_VOL_F
    D = raw.daily.copy()
    after, today = (D["date"] > d).values, (D["date"] == d).values
    for c in ("open", "high", "low", "close"):
        D.loc[after, c] = D.loc[after, c] * f
    for c in ("high", "low", "close"):
        D.loc[today, c] = D.loc[today, c] * f
    D.loc[after | today, "volume"] = D.loc[after | today, "volume"] * L3_VOL_F
    return raw.derive(trades=T, signals=S, m5=B, daily=D)


def _compare_builds(full, world, lots, registry, cols=None, restrict=None) -> dict:
    """Per feature column: exact comparison on `lots` (lot_ids present in both builds)."""
    a, b = full.features.set_index("lot_id"), world.features.set_index("lot_id")
    lots = [i for i in lots if i in b.index and i in a.index]
    dates = full.ids.set_index("lot_id")["date"]
    out = {}
    for c in (cols if cols is not None else [c for c in registry["columns"] if c in a.columns]):
        if c not in b.columns:
            out[c] = {"n": 0, "n_diff": 0, "n_mask_diff": 0, "max_abs_diff": 0.0, "missing_in_world": True}
            continue
        use = lots
        te = registry["columns"][c].get("train_end")
        if te:                                       # a fold-coded column is defined for lots after its training window
            use = [i for i in lots if dates[i] > te]
        if restrict is not None and c in restrict:
            use = [i for i in use if i in restrict[c]]
        out[c] = _cmp(a.loc[use, c], b.loc[use, c]) if use else {"n": 0, "n_diff": 0, "n_mask_diff": 0, "max_abs_diff": 0.0}
    return out


# ------------------------------------------------------------------ L3 cut-world rebuild
def l3_cut_worlds(builder, raw, built=None, *, cuts=None, worlds=("delete", "perturb"), log=None) -> dict:
    built = built if built is not None else builder(raw)
    cuts = cuts if cuts is not None else cut_points(raw.sessions)
    reg = built.registry
    cols = [c for c in reg["columns"] if c in built.features.columns]
    agg = {c: {"n": 0, "n_diff": 0, "n_mask_diff": 0, "max_abs_diff": 0.0, "worlds_failed": []} for c in cols}
    et = built.ids.set_index("lot_id")["entry_time"]
    per_world, missing_lots = [], 0
    for date, hhmm in cuts:
        cut = _cut_ts(date, hhmm)
        before = et.index[(et < cut).values].tolist()
        for w in worlds:
            t0 = time.time()
            wr = world_delete(raw, cut) if w == "delete" else world_perturb(raw, cut)
            wb = builder(wr, include_open=True)
            gone = len(set(before) - set(wb.features["lot_id"]))
            missing_lots += gone
            cmp_ = _compare_builds(built, wb, before, reg, cols)
            for c, d in cmp_.items():
                agg[c]["n"] += d["n"]
                agg[c]["n_diff"] += d["n_diff"]
                agg[c]["n_mask_diff"] += d["n_mask_diff"]
                agg[c]["max_abs_diff"] = max(agg[c]["max_abs_diff"], d["max_abs_diff"])
                if d["n_diff"] or d.get("missing_in_world"):
                    agg[c]["worlds_failed"].append(f"{date} {hhmm} {w}")
            per_world.append({"cut": f"{date} {hhmm}", "world": w, "lots_before_cut": len(before),
                              "lots_missing_in_world": gone, "columns_differing": [c for c, d in cmp_.items() if d["n_diff"]],
                              "seconds": round(time.time() - t0, 1)})
            if log:
                log(f"L3 {date} {hhmm} {w}: {len(before)} lots, differing columns "
                    f"{per_world[-1]['columns_differing']}, lots missing {gone}")
    out = {"columns": {c: _res("FAIL" if (d["n_diff"] or d["worlds_failed"]) else ("PASS" if d["n"] else "NA"), **d)
                       for c, d in agg.items()},
           "build": {"L3_rows": _res("FAIL" if missing_lots else "PASS", lots_missing_in_worlds=missing_lots,
                                     rebuilds=len(per_world))},
           "worlds": per_world}
    return out


# ------------------------------------------------------------------ L4 later-class perturbation
class _BarIndex:
    """Row slices of the raw bars per (symbol, date) / symbol, for the per-lot as-of worlds."""

    def __init__(self, raw):
        self.m5 = raw.m5.sort_values(["symbol", "date", "timestamp"], kind="mergesort").reset_index(drop=True)
        self.end = (self.m5["timestamp"] + pd.Timedelta(minutes=5)).values
        key = (self.m5["symbol"] + "|" + self.m5["date"]).values
        chg = np.flatnonzero(np.r_[True, key[1:] != key[:-1]])
        self.mpos = {key[s]: (s, e) for s, e in zip(chg, np.r_[chg[1:], len(key)])}
        self.daily = raw.daily.sort_values(["symbol", "date"], kind="mergesort").reset_index(drop=True)
        self.daily["volume"] = self.daily["volume"].astype(float)
        sym = self.daily["symbol"].values
        chg = np.flatnonzero(np.r_[True, sym[1:] != sym[:-1]])
        self.dpos = {sym[s]: (s, e) for s, e in zip(chg, np.r_[chg[1:], len(sym)])}

    def bars(self, symbol, date, t_cut):
        parts = []
        for s in dict.fromkeys([symbol, "SPY"]):
            if f"{s}|{date}" in self.mpos and t_cut is not None:
                a, b = self.mpos[f"{s}|{date}"]
                keep = self.end[a:b] <= np.datetime64(t_cut.tz_convert("UTC").tz_localize(None))
                parts.append(self.m5.iloc[a:b][keep])
        return pd.concat(parts) if parts else self.m5.iloc[0:0]

    def days(self, symbol, date, with_open):
        """Daily bars of earlier sessions, plus the session's own row as a date stamp: its open when `with_open`
        (K1 / K2 worlds), nothing at all in the K0 world (the v0 code stores the prior-day figures on that row)."""
        if symbol not in self.dpos:
            return self.daily.iloc[0:0]
        a, b = self.dpos[symbol]
        g = self.daily.iloc[a:b]
        g = g[g["date"] <= date].copy()
        g.loc[g["date"] == date, ["high", "low", "close", "volume"] + ([] if with_open else ["open"])] = np.nan
        return g


def asof_lots(built, n=L4_N, seed=L4_SEED) -> tuple[list, list]:
    """The L4(iii) lots: n sampled (seed 6) + every lot with a 5-minute boundary between signal stamp and fill."""
    W = built.work
    rng = np.random.default_rng(seed)
    samp = W["lot_id"].values[np.sort(rng.choice(len(W), size=min(n, len(W)), replace=False))].tolist()
    has = W["sig_ts"].notna()
    cross = has & (W["sig_ts"].dt.floor("5min") != W["entry_time"].dt.floor("5min"))
    boundary = W.loc[cross, "lot_id"].tolist()
    return samp, boundary


_POOL_FN: dict = {}


def _pool_call(lot):
    return _POOL_FN["one"](lot)


def l4_perturb(builder, raw, built=None, *, n=L4_N, seed=L4_SEED, parts=("i", "ii", "iii"), workers=1, log=None) -> dict:
    built = built if built is not None else builder(raw)
    reg = built.registry
    cols = [c for c in reg["columns"] if c in built.features.columns]
    out = {"columns": {c: {"status": "NA", "parts": {}} for c in cols}, "build": {}, "info": {}}
    all_lots = built.features["lot_id"].tolist()

    def put(c, part, d):
        st = "FAIL" if (d["n_diff"] or d.get("missing_in_world")) else ("PASS" if d["n"] else "NA")
        out["columns"][c]["parts"][part] = dict(d, status=st)
        out["columns"][c]["status"] = _worst([out["columns"][c]["status"], st])

    # (i) fill prices x 1.01: columns stamped K0 / K1 must not move
    if "i" in parts:
        T = raw.trades.copy()
        T["entry"] = T["entry"] * L4_FILL_F
        wb = builder(raw.derive(trades=T))
        k01 = [c for c in cols if reg["columns"][c]["known_at"] in ("K0", "K1")]
        for c, d in _compare_builds(built, wb, all_lots, reg, k01).items():
            put(c, "i_fill_x1.01", d)
        out["info"]["i"] = {"columns_tested": len(k01), "lots_in_both": int(len(set(all_lots) & set(wb.features["lot_id"])))}
        if log:
            log(f"L4(i): {len(k01)} K0 / K1 columns")
    # (ii) own-lot K3 fields scrambled on a sample: no feature of those lots may move
    if "ii" in parts:
        rng = np.random.default_rng(seed)
        W = built.work.set_index("lot_id")
        S = W.index.values[np.sort(rng.choice(len(W), size=min(n, len(W)), replace=False))]
        T = raw.trades.copy()
        lid = (T["acct"] + ":" + T["id"].astype(str)).values
        pos = pd.Series(np.arange(len(T)), index=lid).reindex(S).values
        perm = rng.permutation(pos)
        ix = T.index[pos]
        for c in ("exit_reason", "mfe_r", "mae_r", "r_multiple"):
            T.loc[ix, c] = T[c].values[perm]
        for c in ("pnl", "pnl_adj"):
            T.loc[ix, c] = -1.5 * T[c].values[pos]
        T.loc[ix, "exit"] = 2 * T["entry"].values[pos] - T["exit"].values[pos]
        T.loc[ix, "exit_time"] = T.loc[ix, "exit_time"] + pd.to_timedelta(rng.integers(60, 1800, len(ix)), unit="s")
        tm = T["trade_meta"].astype(object).values[pos]
        T.loc[ix, "trade_meta"] = [(_meta_prefix(m) + ";costs=lr8") if ";touch_fill" in str(m)
                                   else (_meta_prefix(m) + ";touch_fill;costs=lr8") for m in tm]
        wb = builder(raw.derive(trades=T))
        # a record column legitimately moves when ANOTHER scrambled lot of the family closed before this fill
        ws = W.loc[S, ["family", "entry_time", "exit_time"]]
        first_exit = ws.groupby("family")["exit_time"].transform("min")
        free = set(ws.index[(first_exit >= ws["entry_time"]).values])
        rec = {c: free for c in cols if reg["columns"][c].get("record_built")}
        for c, d in _compare_builds(built, wb, list(S), reg, cols, restrict=rec).items():
            put(c, "ii_own_K3_scrambled", d)
        out["info"]["ii"] = {"lots_scrambled": int(len(S)), "lots_free_for_record_columns": int(len(free))}
        if log:
            log(f"L4(ii): {len(S)} lots scrambled, {len(free)} usable for record columns")
    # (iii) per-lot bar as-of: bars after the column's stamped time physically removed, plain loop
    if "iii" in parts:
        samp, boundary = asof_lots(built, n, seed)
        lots = list(dict.fromkeys(samp + boundary))
        bi = _BarIndex(raw)
        W = built.work.set_index("lot_id")
        F = built.features.set_index("lot_id")
        tlid = (raw.trades["acct"] + ":" + raw.trades["id"].astype(str)).values
        tpos = pd.Series(np.arange(len(raw.trades)), index=tlid)
        sig_key = pd.Series(np.arange(len(raw.signals)),
                            index=(raw.signals["acct"] + "|" + raw.signals["broker_order_id"].astype(str)).values)
        bar_cols = {k: [c for c in cols if reg["columns"][c].get("bar_built") and reg["columns"][c]["known_at"] == k]
                    for k in ("K0", "K1", "K2")}
        acc = {c: {"n": 0, "n_diff": 0, "n_mask_diff": 0, "max_abs_diff": 0.0, "n_diff_boundary_lots": 0} for k in bar_cols
               for c in bar_cols[k]}
        bset, t0 = set(boundary), time.time()

        def one(lot):
            """One lot: three private worlds (K0 / K1 / K2), bars after the stamped time physically removed."""
            w = W.loc[lot]
            tr = raw.trades.iloc[[tpos[lot]]]
            sk = f"{w['acct']}|{tr['broker_order_id'].iloc[0]}"
            sg = raw.signals.iloc[[sig_key[sk]]] if sk in sig_key.index else raw.signals.iloc[0:0]
            rows, skip = [], 0
            for k, t_cut, with_open in (("K0", None, False), ("K1", w["sig_ts"], True), ("K2", w["entry_time"], True)):
                if not bar_cols[k]:
                    continue
                if k == "K1" and pd.isna(t_cut):
                    skip += 1
                    continue
                mini = raw.derive(trades=tr, signals=sg, m5=bi.bars(w["symbol"], w["date"], t_cut),
                                  daily=bi.days(w["symbol"], w["date"], with_open))
                mb = builder(mini, include_open=True).features
                for c in bar_cols[k]:
                    if c not in mb.columns or len(mb) != 1:
                        rows.append((c, 1, 1, 0.0))
                        continue
                    d = _cmp(F.loc[[lot], c], mb[c])
                    rows.append((c, d["n_diff"], d["n_mask_diff"], d["max_abs_diff"]))
            return lot, rows, skip

        if workers and workers > 1:                  # same loop, forked (the closure is inherited, nothing pickled)
            import multiprocessing as mp
            _POOL_FN["one"] = one
            with mp.get_context("fork").Pool(workers) as pool:
                results = pool.map(_pool_call, lots, chunksize=25)
        else:
            results = []
            for j, lot in enumerate(lots):
                results.append(one(lot))
                if log and (j + 1) % 500 == 0:
                    log(f"L4(iii): {j + 1} of {len(lots)} lots, {round(time.time() - t0)} s")
        skipped = 0
        for lot, rows, skip in results:
            skipped += skip
            for c, nd, nm, mad in rows:
                acc[c]["n"] += 1
                acc[c]["n_diff"] += nd
                acc[c]["n_mask_diff"] += nm
                acc[c]["max_abs_diff"] = max(acc[c]["max_abs_diff"], mad)
                acc[c]["n_diff_boundary_lots"] += int(bool(nd) and lot in bset)
        if log:
            log(f"L4(iii): {len(lots)} lots, {round(time.time() - t0)} s")
        for c, d in acc.items():
            put(c, "iii_bar_asof", d)
        out["info"]["iii"] = {"lots_sampled": len(samp), "boundary_lots": len(boundary), "lots_tested": len(lots),
                              "K1_worlds_skipped_no_signal_row": skipped,
                              "columns_by_class": {k: len(v) for k, v in bar_cols.items()}}
    return out


# ------------------------------------------------------------------ L5 teeth
def shift_bars(raw, bars: int = 1):
    """A look-ahead planted in the harness: every 5-minute bar is stamped `bars` bars EARLIER than it was, so a
    rebuild reads one bar ahead of the as-of rule."""
    B = raw.m5.copy()
    B["timestamp"] = B["timestamp"] - pd.Timedelta(minutes=5 * bars)
    return raw.derive(m5=B)


def l5_teeth(builder, raw, built=None, *, cut=L5_CUT, log=None) -> dict:
    built = built if built is not None else builder(raw)
    reg = built.registry

    def shifted(r, **kw):
        return builder(shift_bars(r), **kw)
    sb = shifted(raw)
    m5c = [c for c in reg["columns"] if reg["columns"][c].get("m5_built") and c in built.features.columns]
    a, b = built.features.set_index("lot_id"), sb.features.set_index("lot_id").reindex(built.features["lot_id"])
    share = {}
    for c in m5c:
        x, y = _num(a[c]), _num(b[c])
        nn = ~np.isnan(x)
        share[c] = float((~((x == y) | (np.isnan(x) & np.isnan(y))))[nn].mean()) if nn.any() else float("nan")
    date = raw.sessions[min(cut[0], len(raw.sessions)) - 1]
    l3 = l3_cut_worlds(shifted, raw, sb, cuts=[(date, cut[1])], worlds=("delete",), log=log)
    caught = [c for c in m5c if l3["columns"].get(c, {}).get("status") == "FAIL"]
    low = [c for c in m5c if not (share[c] >= THRESH["L5_min_changed_share"])]
    valid = bool(m5c) and not low and bool(caught)
    return {"columns": {}, "build": {"L5_teeth": _res("PASS" if valid else "INVALID", changed_share=share,
                                                      columns_below_50pct=low, l3_failed_columns=caught,
                                                      cut=f"{date} {cut[1]}", m5_columns=len(m5c))}}


# ------------------------------------------------------------------ L6 missingness vs outcome
def l6_missingness(X: pd.DataFrame, registry: dict, *, r_col="r", cols=None) -> dict:
    """X: ids (strategy, acct, date) + features + r. Outcome used only to test the missing mask of a column."""
    cols = cols if cols is not None else feature_cols(registry, X)
    r, stats_, pvals = X[r_col].astype(float), {}, {}
    for c in cols:
        m = X[c].isna()
        share = float(m.mean())
        if not (0 < share < 1):
            stats_[c] = {"missing_share": share, "tested": False}
            continue
        g3 = m.groupby([X["strategy"], X["acct"], X["date"]]).transform("mean")
        s = float(((g3 == 0) | (g3 == 1)).mean())
        Z = pd.DataFrame({"setup": X["strategy"].values, "date": X["date"].values, "m": m.values, "r": r.values}).dropna(subset=["r"])
        # inside (setup, session) cells with >= 2 missing and >= 2 present lots
        cell = Z.groupby(["date", "setup"]).agg(nm=("m", "sum"), n=("m", "size"),
                                                rm=("r", lambda v: v[Z.loc[v.index, "m"]].mean()),
                                                rp=("r", lambda v: v[~Z.loc[v.index, "m"]].mean())).reset_index()
        cell = cell[(cell["nm"] >= L6_MIN_CELL) & (cell["n"] - cell["nm"] >= L6_MIN_CELL)]
        cell["gap"] = cell["rm"] - cell["rp"]
        day_c = cell.groupby("date").apply(lambda g: float(np.average(g["gap"], weights=g["n"])), include_groups=False) \
            if len(cell) else pd.Series(dtype=float)
        gc, tc, nc = _tstat(day_c.values)
        # pooled per session (>= 5 lots each side)
        pd_ = Z.groupby("date").agg(nm=("m", "sum"), n=("m", "size"),
                                    rm=("r", lambda v: v[Z.loc[v.index, "m"]].mean()),
                                    rp=("r", lambda v: v[~Z.loc[v.index, "m"]].mean()))
        pd_ = pd_[(pd_["nm"] >= L6_MIN_POOLED) & (pd_["n"] - pd_["nm"] >= L6_MIN_POOLED)]
        gp, tp, np_ = _tstat((pd_["rm"] - pd_["rp"]).values)
        cell_ok, pooled_ok = nc >= L6_MIN_SESSIONS and np.isfinite(tc), np_ >= L6_MIN_SESSIONS and np.isfinite(tp)
        which = "cell" if cell_ok else ("pooled" if pooled_ok else None)
        stats_[c] = {"missing_share": share, "tested": which is not None, "structural_share": s,
                     "structural": s >= THRESH["L6_structural_share"], "which": which,
                     "cell": {"gap_r": gc, "day_t": tc, "sessions": nc, "cells": int(len(cell)),
                              "lots": int(cell["n"].sum()) if len(cell) else 0},
                     "pooled": {"gap_r": gp, "day_t": tp, "sessions": np_},
                     "missing_lots": _robust(r[m], X.loc[m, "date"]), "present_lots": _robust(r[~m], X.loc[~m, "date"])}
        if which:
            pvals[c] = _p_two(tc, nc) if which == "cell" else _p_two(tp, np_)
            stats_[c]["p"] = pvals[c]
    ph = holm(pvals)
    out = {}
    for c in cols:
        d = stats_[c]
        if not d.get("tested"):
            out[c] = _res("NA" if not (0 < d["missing_share"] < 1) else "PASS", **d,
                          why="never / always missing" if not (0 < d["missing_share"] < 1) else "too few sessions to test")
            continue
        d["p_holm"] = ph[c]
        gap = d[d["which"]]["gap_r"]
        hit = abs(gap) >= THRESH["L6_gap_r"] and ph[c] < THRESH["L6_holm_fail"]
        if hit and not d["structural"]:
            st = "FAIL"
        elif hit or ph[c] < THRESH["L6_holm_warn"]:
            st = "WARN"
        else:
            st = "PASS"
        out[c] = _res(st, **d)
    return {"columns": out, "build": {}, "family_size": len(pvals)}


# ------------------------------------------------------------------ L7 too-good screen
def _session_rank_corr(x: np.ndarray, y: np.ndarray, date: np.ndarray, min_lots: int) -> pd.Series:
    out = {}
    ok = ~np.isnan(x) & ~np.isnan(y)
    df = pd.DataFrame({"x": x[ok], "y": y[ok], "d": date[ok]})
    for d, g in df.groupby("d"):
        if len(g) >= min_lots and g["x"].nunique() > 1 and g["y"].nunique() > 1:
            out[d] = float(stats.spearmanr(g["x"], g["y"]).correlation)
    return pd.Series(out, dtype=float)


def _perm_percentile(x, y, date, min_lots, draws, seed=7) -> float:
    """Descriptive only (not a valid null on its own, catalogue C3): percentile of |mean per-session rank corr|
    among `draws` within-session permutations of the outcome."""
    rng = np.random.default_rng(seed)
    ok = ~np.isnan(x) & ~np.isnan(y)
    df = pd.DataFrame({"x": x[ok], "y": y[ok], "d": date[ok]})
    obs, sims = [], []
    for _, g in df.groupby("d"):
        if len(g) < min_lots or g["x"].nunique() <= 1 or g["y"].nunique() <= 1:
            continue
        rx, ry = stats.rankdata(g["x"].values), stats.rankdata(g["y"].values)
        rx, ry = rx - rx.mean(), ry - ry.mean()
        den = math.sqrt((rx ** 2).sum() * (ry ** 2).sum())
        obs.append(float(rx @ ry / den))
        P = rng.permuted(np.tile(ry, (draws, 1)), axis=1)
        sims.append(P @ rx / den)
    if not obs:
        return float("nan")
    sim = np.abs(np.mean(np.vstack(sims), axis=0))
    return float((sim < abs(np.mean(obs))).mean())


def l7_too_good(X: pd.DataFrame, registry: dict, *, r_col="r", cols=None, descriptive=True) -> dict:
    cols = cols if cols is not None else feature_cols(registry, X)
    date, r = X["date"].values, X[r_col].astype(float).values
    ex = X.attrs.get("exit_col") or ("exit_reason" if "exit_reason" in X.columns else None)
    tgt = stp = None
    if descriptive and ex:
        e = X[ex].fillna("").astype(str)
        tgt = e.str.contains("target").astype(float).values
        stp = (e.str.contains("stop") | (e == "breakeven")).astype(float).values
    st_, pv = {}, {}
    for c in cols:
        x = _num(X[c])
        sp = _session_rank_corr(x, r, date, L7_MIN_LOTS)
        mean, t, n = _tstat(sp.values)
        st_[c] = {"mean_session_rank_corr": mean, "day_t": t, "sessions": n,
                  "sessions_positive": float((sp > 0).mean()) if len(sp) else float("nan")}
        if np.isfinite(t):
            pv[c] = _p_two(t, n)
            st_[c]["p"] = pv[c]
        if descriptive:
            st_[c]["descriptive"] = {"perm_percentile_200": _perm_percentile(x, r, date, L7_MIN_LOTS, L7_PERM_DRAWS)}
            for nm, y in (("vs_target_exit", tgt), ("vs_stop_exit", stp)):
                if y is not None:
                    m2, t2, n2 = _tstat(_session_rank_corr(x, y, date, L7_MIN_LOTS).values)
                    st_[c]["descriptive"][nm] = {"mean_session_rank_corr": m2, "day_t": t2, "sessions": n2}
    ph = holm(pv)
    out = {}
    for c in cols:
        d = st_[c]
        if c not in pv:
            out[c] = _res("NA", **d, why="too few sessions with >= 30 non-missing lots, or no variation")
            continue
        d["p_holm"] = ph[c]
        over = abs(d["mean_session_rank_corr"]) >= THRESH["L7_size"] and abs(d["day_t"]) >= THRESH["L7_day_t"]
        path = bool(registry["columns"][c].get("path"))
        st = ("WARN-path" if path else "FAIL") if over else ("WARN" if ph[c] < THRESH["L7_holm_warn"] else "PASS")
        out[c] = _res(st, **d, path=path)
    return {"columns": out, "build": {}, "family_size": len(pv)}


# ------------------------------------------------------------------ the section-7 regressor (train.py settings)
def _wf_regressor(X: pd.DataFrame, inputs: list[str], r_col="r"):
    """train.walk_forward's regressor and folds (PLAN.md sections 4 and 8), kept fitted: expanding window, first
    test after 20 sessions, 5-session blocks, 1-session purge, target clipped to [-3, 3]."""
    from sklearn.ensemble import HistGradientBoostingRegressor
    days, folds = sorted(X["date"].unique()), []
    cat = [inputs.index("fam_code")] if "fam_code" in inputs else None
    for s in range(v0train.MIN_TRAIN + v0train.PURGE, len(days), v0train.BLOCK):
        tr = X[X["date"].isin(days[:s - v0train.PURGE]) & X[r_col].notna()]
        te = X[X["date"].isin(days[s:s + v0train.BLOCK]) & X[r_col].notna()]
        if not len(tr) or not len(te):
            continue
        m = HistGradientBoostingRegressor(categorical_features=cat, **v0train.HP).fit(tr[inputs], tr[r_col].clip(-3, 3))
        folds.append((m, te))
    return folds


def _score(folds, inputs, r_col="r", permute=None, rng=None) -> float:
    parts = []
    for m, te in folds:
        Z = te[inputs].copy()
        if permute is not None:
            v = Z[permute].values.copy()
            for _, ix in te.groupby("date").indices.items():
                v[ix] = v[rng.permutation(ix)]
            Z[permute] = v
        parts.append(pd.DataFrame({"date": te["date"].values, "r": te[r_col].values, "p": m.predict(Z)}))
    if not parts:
        return float("nan")
    P = pd.concat(parts, ignore_index=True)
    sp = v0train.per_day_spearman(P, "p")
    return float(sp.mean()) if len(sp) else float("nan")


def section7_frame(X: pd.DataFrame) -> pd.DataFrame:
    """fam_code as published (train.prep: whole-window top 40 - a known fault, kept for a like-for-like read)."""
    return v0train.prep(X.drop(columns=["fam_code"], errors="ignore"))


def l8_permutation(X: pd.DataFrame, registry: dict, *, inputs=None, extra_inputs=None, r_col="r", seeds=L8_SEEDS,
                   log=None) -> dict:
    """Inputs default to the section-7 list (30 v0 columns + fam_code) + every plug-in column of the registry."""
    Z = section7_frame(X)
    if inputs is None:
        plug = [c for c, e in registry["columns"].items() if e.get("plugin") and c in Z.columns
                and c not in v6.V0_FEATURES and c not in v6.DEC_COLS and c != "fam_code"]
        inputs = v6.V0_FEATURES + ["fam_code"] + plug + list(extra_inputs or [])
    inputs = list(dict.fromkeys(inputs))
    folds = _wf_regressor(Z, inputs, r_col)
    base = _score(folds, inputs, r_col)
    out = {}
    for c in inputs:
        drops = [base - _score(folds, inputs, r_col, permute=c, rng=np.random.default_rng(s)) for s in seeds]
        md = float(np.nanmean(drops)) if np.isfinite(drops).any() else float("nan")
        st = "NA" if not np.isfinite(md) else "FAIL" if md >= THRESH["L8_fail_drop"] else \
            "WARN" if md >= THRESH["L8_warn_drop"] else "PASS"
        out[c] = _res(st, mean_drop=md, drops=[float(d) for d in drops], base_session_rank_corr=base)
        if log:
            log(f"L8 {c}: mean drop {md:+.4f}")
    cols = {c: out.get(c, _res("NA", why="not an input of the section-7 regressor")) for c in feature_cols(registry, X)}
    cols.update({c: v for c, v in out.items() if c not in cols})
    return {"columns": cols, "build": {"L8_fit": _res("PASS" if np.isfinite(base) else "NA", base_session_rank_corr=base,
                                                       folds=len(folds), inputs=inputs, fits=1,
                                                       oos_lots=int(sum(len(te) for _, te in folds)))}}


# ------------------------------------------------------------------ L9 shuffled-outcome rebuild
def l9_shuffled_outcome(builder, raw, built=None, *, seeds=L9_SEEDS, inputs=None, log=None) -> dict:
    """A pipeline check (5 draws), NOT a null distribution for a score: R is permuted across all lots, the record
    columns are REBUILT from the permuted R by the builder, the section-7 regressor is re-fitted walk-forward and
    scored against the permuted R."""
    built = built if built is not None else builder(raw)
    L = built.labels
    ok = L["r"].notna().values
    vals = []
    for s in seeds:
        rng = np.random.default_rng(s)
        rp = L["r"].values.copy()
        rp[ok] = rng.permutation(rp[ok])
        pb = builder(raw, r_override=pd.Series(rp, index=L["lot_id"].values))
        X = _frame(pb.features, pb.labels[["lot_id", "r"]], pb.registry, pb.ids)
        Z = section7_frame(X)
        if inputs is None:
            plug = [c for c, e in pb.registry["columns"].items() if e.get("plugin") and c in Z.columns
                    and c not in v6.V0_FEATURES and c not in v6.DEC_COLS and c != "fam_code"]
            use = v6.V0_FEATURES + ["fam_code"] + plug
        else:
            use = list(inputs)
        vals.append(_score(_wf_regressor(Z, use), use))
        if log:
            log(f"L9 seed {s}: per-session rank corr vs permuted R {vals[-1]:+.4f}")
    fin = [v for v in vals if np.isfinite(v)]
    mean = float(np.mean(fin)) if fin else float("nan")
    st = "NA" if not fin else "FAIL" if (abs(mean) >= THRESH["L9_mean"] or max(abs(v) for v in fin) >= THRESH["L9_any"]) else "PASS"
    rec = [c for c, e in built.registry["columns"].items() if e.get("record_built")]
    return {"columns": {c: _res(st, why="record column rebuilt from the permuted outcome: see build.L9_pipeline")
                        for c in rec},
            "build": {"L9_pipeline": _res(st, mean_of_draws=mean, draws=[float(v) for v in vals], seeds=list(seeds),
                                          fits=len(seeds))}}


# ------------------------------------------------------------------ the battery
FRAME_TESTS = ["L1", "L6", "L7", "L8"]
BUILDER_TESTS = ["L1", "L2", "L3", "L4", "L5", "L6", "L7", "L8", "L9"]


def run_battery(features=None, labels=None, registry=None, builder=None, *, ids=None, raw=None, tests=None,
                label_start="K2", requested=None, cuts=None, l3_worlds=("delete", "perturb"), n_asof=L4_N,
                l4_parts=("i", "ii", "iii"), l4_workers=1, l8_inputs=None, scan_roots=None, scripts=None,
                log=None) -> dict:
    """Frame mode (builder=None): L1, L6, L7, L8 on the given frames (`features` may carry the id columns, or pass
    `ids`; `labels` needs lot_id and r, optionally exit_reason for the descriptive lines).
    Builder mode: `builder(raw, **kw) -> v6.Built` and `raw` (v6.load_raw) add L2-L5 and L9; the frames are then
    taken from builder(raw)."""
    t0 = time.time()
    built = None
    if builder is not None:
        assert raw is not None, "builder mode needs raw (v6.load_raw)"
        built = builder(raw)
        ids, features, registry = built.ids, built.features, built.registry
        labels = built.labels.merge(built.audit[["lot_id"] + v6.LABEL_FILE_EXTRA], on="lot_id")
    assert features is not None and labels is not None and registry is not None
    tests = list(tests) if tests is not None else (BUILDER_TESTS if builder is not None else FRAME_TESTS)
    lab_core = labels[[c for c in labels.columns if c not in v6.LABEL_FILE_EXTRA]]
    X = _frame(features, labels, registry, ids)
    cols = feature_cols(registry, X)
    res = {"mode": "builder" if builder is not None else "frame", "tests_run": [], "thresholds": THRESH,
           "source": "Live (paper fills, run 1), R after LR8 costs; outcomes used only to test columns for leaks",
           "lots": int(len(X)), "sessions": int(X["date"].nunique()) if "date" in X else None,
           "columns": {c: {} for c in cols}, "build": {}, "census": {}, "detail": {}}

    def merge(name, out):
        res["tests_run"].append(name)
        for c, d in out.get("columns", {}).items():
            res["columns"].setdefault(c, {})[name] = d
        for k, d in out.get("build", {}).items():
            res["build"][k] = d
        res["census"].update(out.get("census", {}))
        extra = {k: v for k, v in out.items() if k not in ("columns", "build", "census")}
        if extra:
            res["detail"][name] = extra
        if log:
            log(f"{name} done ({round(time.time() - t0)} s)")

    if "L1" in tests:
        merge("L1", l1_provenance(features[["lot_id"] + cols], lab_core, registry, label_start=label_start,
                                  requested=requested, built=built, raw=raw if builder is not None else None))
    if builder is not None:
        if "L2" in tests:
            merge("L2", l2_sources(built, raw, scan_roots=scan_roots, scripts=scripts))
        if "L3" in tests:
            merge("L3", l3_cut_worlds(builder, raw, built, cuts=cuts, worlds=l3_worlds, log=log))
        if "L4" in tests:
            merge("L4", l4_perturb(builder, raw, built, n=n_asof, parts=l4_parts, workers=l4_workers, log=log))
        if "L5" in tests:
            merge("L5", l5_teeth(builder, raw, built, log=log))
    need = {"strategy", "acct", "date"}
    if "L6" in tests:
        assert need <= set(X.columns), "L6 needs strategy, acct and date (pass ids=)"
        merge("L6", l6_missingness(X, registry))
    if "L7" in tests:
        merge("L7", l7_too_good(X, registry))
    if "L8" in tests:
        assert "family" in X.columns, "L8 needs family (pass ids=)"
        merge("L8", l8_permutation(X, registry, inputs=l8_inputs, log=log))
    if builder is not None and "L9" in tests:
        merge("L9", l9_shuffled_outcome(builder, raw, built, log=log))
    for c in list(res["columns"]):
        per = res["columns"][c]
        per["worst"] = _worst([d.get("status") for d in per.values() if isinstance(d, dict)])
    res["summary"] = {
        "columns_fail": sorted(c for c, d in res["columns"].items() if d["worst"] == "FAIL"),
        "columns_warn": sorted(c for c, d in res["columns"].items() if d["worst"] in ("WARN", "WARN-path")),
        "build_fail": sorted(k for k, d in res["build"].items() if d["status"] in ("FAIL", "INVALID")),
        "matrix": {c: {t: d[t]["status"] for t in res["tests_run"] if t in d} for c, d in res["columns"].items()},
        "seconds": round(time.time() - t0, 1)}
    res["summary"]["fail_any"] = bool(res["summary"]["columns_fail"] or res["summary"]["build_fail"])
    return res


def _json(o):
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, (np.bool_,)):
        return bool(o)
    if isinstance(o, (set, tuple)):
        return list(o)
    return str(o)


def selftest() -> int:
    """Synthetic frames only (no journal, no bar): noise columns must pass L6 / L7 / L8 and three planted faults
    (an outcome copy, outcome-linked missingness, a K3 source) must FAIL. Proves the frame-mode tests run and bite."""
    rng = np.random.default_rng(6)
    n_s, n_l = 40, 400
    days = [d.strftime("%Y-%m-%d") for d in pd.bdate_range("2026-10-06", periods=n_s)]
    n = n_s * n_l
    ids = pd.DataFrame({"lot_id": [f"x:{i}" for i in range(n)], "date": np.repeat(days, n_l),
                        "strategy": [f"F{k % 7}-s{k % 20}" for k in rng.integers(0, 20, n)],
                        "acct": rng.choice(["a", "b", "c"], n)})
    ids["family"] = ids["strategy"].str.split("-").str[0]
    r = rng.standard_t(4, n) * 0.8 - 0.1
    F = pd.DataFrame({"lot_id": ids["lot_id"]})
    for c in v6.V0_FEATURES:
        F[c] = rng.normal(size=n)
    F["clean_missing"] = np.where(rng.random(n) < 0.3, np.nan, rng.normal(size=n))
    F["leak_value"] = r + rng.normal(0, 1.0, n)
    F["leak_missing"] = np.where((r > 0.5) & (rng.random(n) < 0.8), np.nan, rng.normal(size=n))
    F["leak_source"] = rng.normal(size=n)
    reg = {"columns": {c: {"sources": ["signals.info"], "known_at": "K1", "path": False, "plugin": c not in v6.V0_FEATURES,
                           "record_built": False} for c in F.columns if c != "lot_id"}, "labels": ["r"], "audit": []}
    reg["columns"]["leak_source"]["sources"] = ["trades.meta"]
    L = pd.DataFrame({"lot_id": ids["lot_id"], "r": r, "exit_reason": np.where(r > 1, "target", "stop")})
    res = run_battery(F, L, reg, ids=ids)
    m, fails = res["summary"]["matrix"], []

    def check(name, cond):
        print(("ok   " if cond else "FAIL ") + name)
        if not cond:
            fails.append(name)
    noise = v6.V0_FEATURES + ["clean_missing"]
    check("L1 fails the K3-sourced column only", m["leak_source"]["L1"] == "FAIL" and all(m[c]["L1"] == "PASS" for c in noise))
    check("L6 fails outcome-linked missingness, not random missingness",
          m["leak_missing"]["L6"] == "FAIL" and m["clean_missing"]["L6"] != "FAIL")
    check("L7 fails the outcome copy and no noise column", m["leak_value"]["L7"] == "FAIL"
          and not any(m[c]["L7"] == "FAIL" for c in noise))
    check("L8 fails the outcome copy and no noise column", m["leak_value"]["L8"] == "FAIL"
          and not any(m[c]["L8"] == "FAIL" for c in noise))
    check("worst-of rule", res["columns"]["leak_value"]["worst"] == "FAIL" and res["summary"]["fail_any"])
    print(f"selftest: {5 - len(fails)} of 5 checks passed (synthetic data; no real lot was read)")
    return 1 if fails else 0


def main():
    a = sys.argv[1:]
    if a[:1] == ["selftest"]:
        raise SystemExit(selftest())
    if len(a) < 3:
        raise SystemExit(__doc__)
    fpath, lpath, opath, rest = a[0], a[1], a[2], a[3:]
    reg_path, bargs, tests, label_start = None, None, None, "K2"
    i = 0
    while i < len(rest):
        if rest[i] == "--builder":
            bargs, i = (rest[i + 1], rest[i + 2]), i + 3
        elif rest[i] == "--tests":
            tests, i = rest[i + 1].split(","), i + 2
        elif rest[i] == "--label-start":
            label_start, i = rest[i + 1], i + 2
        else:
            reg_path, i = rest[i], i + 1

    def log(m):
        print(time.strftime("%H:%M:%S"), m, flush=True)
    if bargs:
        raw = v6.load_raw(*bargs)
        res = run_battery(builder=v6.build_from_raw, raw=raw, tests=tests, label_start=label_start, log=log)
    else:
        F, L = pd.read_parquet(fpath), pd.read_parquet(lpath)
        reg_path = reg_path or str(Path(fpath).with_name("v6_registry.json"))
        reg = json.loads(Path(reg_path).read_text())
        assert F["date"].max() <= v6.LAST_ALLOWED and F["date"].min() >= v6.FIRST_ALLOWED, "date fence"
        res = run_battery(F, L, reg, tests=tests, label_start=label_start, log=log)
    Path(opath).write_text(json.dumps(res, indent=1, default=_json))
    s = res["summary"]
    print(json.dumps({"mode": res["mode"], "tests": res["tests_run"], "columns_fail": s["columns_fail"],
                      "columns_warn": s["columns_warn"], "build_fail": s["build_fail"], "seconds": s["seconds"]}, indent=1))


if __name__ == "__main__":
    main()
