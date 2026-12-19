"""UP1218-GEN pass 1: the repo's Setup Generator with the SPY-OPN60 gate forced as a fixed precondition.
Uses mcf.research.generator functions only (no new simulator). Educational only - not financial advice."""
import json
import pickle
import sys
import time

import os  # noqa: E402
S = os.environ.get("UP1218_SCRATCH", "<scratch>/up1218")
sys.path.insert(0, S + "/code")
OUT = S + "/work/gen"
MCF = "/home/user/MCF"

import numpy as np
import pandas as pd

from mcf.research.arena import data as AD
lib = AD._lib()
from pathlib import Path
lib.DATA = Path(MCF + "/research/history2y/data")
from mcf.research.generator import data as D, spec as SP, screen as SC, apply as AP
D.HEADTAIL = Path(MCF + "/research/bdi/cwt/test_b/data/headtail.parquet")
D.EARN = Path(MCF + "/research/bdi/earnings/data/earnings_yf.parquet")

# --- grid patches (pre-registered): long only, windows starting >= 10:30
SP.SIDES = ("long",)
for w in ("OPEN", "AM"):
    SP.WINDOWS.pop(w)
assert SC.WINDOWS is SP.WINDOWS
D.OUTS = [f"long_{g}" for g in SP.GEOMS]   # long outcomes only (memory)
D.SIDES = ("long",)

g = pd.read_csv(S + "/work/gate_days.csv")
GATED = set(g.loc[g["OPN60"].astype(bool), "date"])
GATE_INT = {int(d.replace("-", "")) for d in GATED}
FWD0 = 20261006


import datetime as _dt
import pyarrow.dataset as _ds
_DATES = None    # set in the worker: only these session dates are read (all generator calcs are per row / symbol-day)


def _load_month_dates(month, columns=None, context=False):
    p = lib.DATA / "frames" / f"month={month}"
    flt = None if _DATES is None else _ds.field("date").isin([_dt.date.fromisoformat(d) for d in _DATES if d[:7] == month])
    df = _ds.dataset(str(p), format="parquet").to_table(columns=columns, filter=flt).to_pandas()
    df["date"] = pd.to_datetime(df["date"]).dt.date
    if context:
        df = df.merge(lib.load_context(month), on=["date", "tod"], how="left")
    return df.sort_values(["symbol", "date", "tod"], kind="mergesort").reset_index(drop=True)


assert "locked" not in str(lib.DATA / "frames")
lib.load_month = _load_month_dates


def build_gated(m):
    global _DATES
    _DATES = sorted(GATED)
    if not any(d[:7] == m for d in _DATES):
        return m, None
    x = D.build_month(m)
    keep = np.isin(x["date"], list(GATE_INT)) & (x["tod"] >= 1030)
    out = {"sym_names": x.pop("sym_names")}
    for k, v in x.items():
        out[k] = v[keep]
    return m, out


def robust_map(fn, items, t0, workers=2, tries=4):
    """Process pool with retry when a worker is killed (memory pressure from other jobs on this machine)."""
    from concurrent.futures import ProcessPoolExecutor, as_completed
    from concurrent.futures.process import BrokenProcessPool
    from multiprocessing import get_context
    out, todo = {}, list(items)
    for k in range(tries):
        if not todo:
            break
        try:
            with ProcessPoolExecutor(workers if k == 0 else 1, mp_context=get_context("spawn")) as ex:
                fs = {ex.submit(fn, m): m for m in todo}
                for f in as_completed(fs):
                    m, x = f.result()
                    out[m] = x
                    print(f"{m}: done ({time.time()-t0:.0f}s)", flush=True)
        except BrokenProcessPool:
            print("worker killed; retrying remaining serially", flush=True)
        todo = [m for m in items if m not in out]
    assert not todo, todo
    return out


def main():
    t0 = time.time()
    ms = list(AD.months("all"))
    assert not set(ms) & set(AD.LOCKED_MONTHS)
    parts = robust_map(build_gated, ms, t0)
    ms = [m for m in ms if parts[m] is not None and len(parts[m]["tod"])]
    P = D.Panel([parts[m] for m in ms], ms)
    di = np.array([int(d.replace("-", "")) for d in P.days])
    P.split = np.where(di[P.day] <= 20251231, 0, np.where(di[P.day] < FWD0, 1, 2)).astype(np.int8)
    P.n_days_split = [int((di <= 20251231).sum()), int(((di > 20251231) & (di < FWD0)).sum())]
    print(f"panel {P.n} rows, {P.n_days} gated sessions, split days {P.n_days_split} + fwd {int((di >= FWD0).sum())}", flush=True)
    seed = 20261218
    qtab = SC.quantile_table(P, seed=seed)
    acct = AP.load_account()
    prior = {k: AP.spec_from_cfg(v) for k, v in acct["strategies"].items() if k.startswith("GEN-")}
    prior = {k: s for k, s in prior.items() if s is not None}
    avoid = SC.tried_families() | {SP.family_sig([(c[0], c[1]) for c in s.conds], s.side, {"OPEN": (950, 1030), "AM": (950, 1100)}.get(s.window) or SP.WINDOWS[s.window]) for s in prior.values()}
    seen = AP.registry_keys() | {s.key() for s in prior.values()}
    prior = {k: s for k, s in prior.items() if s.window in SP.WINDOWS and s.side == "long"}
    specs, rej = SC.generate(qtab, 3000, seed, seen, avoid)
    print(f"generated {len(specs)} specs rej {rej}; avoid {len(avoid)}", flush=True)
    res = SC.screen(P, specs, workers=3)
    ranked = SC.rank(res)
    by_key = {s.key(): s for s in specs}
    print(f"scored {len(res)} rankable {len(ranked)} tier1 {sum(r['tier1'] for r in ranked)} ({time.time()-t0:.0f}s)", flush=True)
    months = ("2025-06", "2025-07", "2025-12", "2026-03")
    ek = json.loads(Path(OUT + "/existing_keys.json").read_text())   # step0_existing.py (SC.existing_keys on gated days)
    assert tuple(ek["months"]) == months
    first = np.flatnonzero(np.r_[True, P.sd[1:] != P.sd[:-1]])
    key_of = {(str(P.sym_names[P.sym_codes[i]]), str(P.days[P.day[i]])): int(P.sd[i]) for i in first}
    existing = {k: np.array(sorted({key_of[tuple(x)] for x in v if tuple(x) in key_of}), np.int64)
                for k, v in ek["existing"].items()}
    not_checked = ek["not_checked"]
    sd_first = np.r_[True, P.sd[1:] != P.sd[:-1]]
    months_mask = np.zeros(int(P.sd.max()) + 1, bool)
    months_mask[P.sd[sd_first]] = np.isin(np.array([d[:7] for d in P.days[P.day[sd_first]]]), months)
    prior_eval = {k: SC.evaluate(P, s, keep_keys=True) for k, s in prior.items()}
    prior_keys = {k: v["_keys"] for k, v in prior_eval.items()}
    picks = SC.pick(P, by_key, ranked, 15, existing, prior_keys, months_mask=months_mask, min_long=15)
    # extra per-pick stats (same panel): FWD, robust, random
    out = []
    for p in picks:
        s = by_key[p["key"]]
        idx = SC.first_rows(P.sd, SC.spec_mask_idx(P, s))
        r = P.a["r_long_" + s.geom][idx].astype(np.float64)
        ok = np.isfinite(r)
        idx, r = idx[ok], r[ok]
        rec = {k: v for k, v in p.items() if not k.startswith("_")}
        rec["spec"] = s.canon()
        rec["fwd"] = SC._dstats(r[P.split[idx] == 2], P.day[idx][P.split[idx] == 2])
        rec["rows"] = {"day": [str(P.days[d]) for d in P.day[idx]], "r": [round(float(v), 4) for v in r],
                       "ctrl": [None if not np.isfinite(c) else round(float(c), 4) for c in P.control("long_" + s.geom, idx)],
                       "sym": [str(P.sym_names[P.sym_codes[i]]) for i in idx], "tod": [int(P.a["tod"][i]) for i in idx]}
        rec["sample_sd_n"] = int(months_mask[p["_keys"]].sum())
        out.append(rec)
    finalists = [{"key": r["key"], "spec": by_key[r["key"]].canon(), "train": r["train"], "valid": r["valid"],
                  "per_day": r["per_day"], "tier1": r["tier1"], "score": r["score"],
                  "skipped_overlap": r.get("skipped_overlap")} for r in ranked[:60]]
    rep = {"n_tried": len(res), "n_scored": len(ranked), "n_tier1": int(sum(r["tier1"] for r in ranked)),
           "n_tier1_all_res": int(sum(r["tier1"] for r in res)),
           "rejected_before_screen": rej, "prior_families_avoided": len(avoid), "overlap_not_checked": not_checked,
           "overlap_months": months, "panel_rows": int(P.n), "gated_sessions": int(P.n_days),
           "split_days": P.n_days_split, "picks": out, "top60": finalists, "runtime_s": round(time.time() - t0)}
    Path(OUT + "/pass1.json").write_text(json.dumps(rep, indent=1, default=str))
    print(json.dumps({k: rep[k] for k in ("n_tried", "n_scored", "n_tier1", "gated_sessions", "split_days")}), flush=True)
    for p in out:
        print(p["key"], p["spec"]["window"], p["spec"]["geom"], p["spec"]["conds"], p["tier1"], p["score"],
              p["train"]["n"], p["train"]["exp_r"], p["valid"]["n"], p["valid"]["exp_r"], p["fwd"]["n"], p["fwd"]["exp_r"],
              p["per_day"], p["max_overlap"], p["overlap_with"], flush=True)


if __name__ == "__main__":
    main()
