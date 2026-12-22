"""GEN-POOL-1222: research-only Setup Generator batches -> a screened pool (nothing seated, nothing written to config,
assignments, ledger, registry or modules). Educational only - not financial advice.

Same process and defaults as the real batches (GEN-WEEKLY-1220 / GEN-FILL-1221 = `python -m mcf.research.generator run`):
  * the generator's own functions, unchanged: quantile_table (per-batch seed), generate (3,000 random specs per batch,
    registry keys + earlier batches' keys never repeated, prior research families + GEN families avoided), screen
    (first qualifying bar per symbol-day, production-cost R, day-clustered t), rank (tier 1, score), the Setup lab seeds
    (discovery/latest.json of mcf-data, batch 1 only; repeats are seen keys anyway), and the overlap rule of _pick_pass
    (> 0.60 with an enabled setup of any account on the sample months 2025-06 / 2026-03, or with any GEN setup of
    config/account_gen.yaml / an earlier pool pick on the full history -> skipped).
  * Only differences (pool instead of seating): every tier-1 candidate that passes overlap is kept (not the top --n);
    no --min-long pass (the owner: default mix fine, shorts fine); a pool pick's family is avoided in later batches and
    one pick per family is kept (as apply does through the written modules + tried_families).
Stops: a batch with 0 new tier-1 picks after overlap (quality run out), or >= TARGET picks.
Extra per pick: the 2-year-screen result split by SPY day type (SPY 09:50 -> close, up > +0.3%, down < -0.3%, else flat;
from the 1-minute SPY cache), down-day-only flag, and a stated mechanism (mechanism.py).

    python research/gen_pool_1222/code/pool.py --root <trunk worktree> --out research/gen_pool_1222 [--target 200]
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent


def spy_daytypes(cache: Path) -> pd.DataFrame:
    s = pd.read_parquet(cache / "SPY.parquet")
    idx = s.index.tz_convert("America/New_York")
    m = idx.hour * 60 + idx.minute
    s = s.assign(d=idx.strftime("%Y-%m-%d"), m=m)
    a = s[s.m == 589].groupby("d")["close"].last()          # the 09:49 bar closes at 09:50
    z = s[s.m <= 959].groupby("d")["close"].last()           # last RTH bar = the close
    r = (z / a - 1) * 100
    t = np.where(r > 0.3, "up", np.where(r < -0.3, "down", "flat"))
    return pd.DataFrame({"date": r.index, "spy_950_close_pct": r.round(3).to_numpy(), "daytype": t})


def dstats(r, day):
    n = len(r)
    if n == 0:
        return {"n": 0, "exp_r": None, "t": None, "days": 0, "win": None}
    mu = float(r.mean())
    u, inv = np.unique(day, return_inverse=True)
    S = np.bincount(inv, r)
    N = np.bincount(inv)
    se = float(np.sqrt(((S - N * mu) ** 2).sum()) / n)
    return {"n": int(n), "exp_r": round(mu, 4), "t": round(mu / se, 2) if se > 0 else None, "days": int(len(u)),
            "win": round(float((r > 0).mean()), 3)}


def robust(r, day):
    """avg R w/o best day, w/o top 2 days, best-day share (WW-CLUSTER / one-big-day check), on the screen trades."""
    if not len(r):
        return {}
    u, inv = np.unique(day, return_inverse=True)
    S = np.bincount(inv, r)
    N = np.bincount(inv)
    o = np.argsort(-S)
    tot = float(S.sum())
    out = {"best_day_share": round(float(S[o[0]] / tot), 3) if tot > 0 else None}
    for k, lab in ((1, "avg_wo_best_day"), (2, "avg_wo_top2_days")):
        keep = np.ones(len(S), bool)
        keep[o[:k]] = False
        nn = N[keep].sum()
        out[lab] = round(float(S[keep].sum() / nn), 4) if nn else None
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True, help="checkout whose config/registry is the current lineup (trunk)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--target", type=int, default=200)
    ap.add_argument("--specs", type=int, default=3000)
    ap.add_argument("--seed0", type=int, default=2026122201)
    ap.add_argument("--max-batches", type=int, default=40)
    ap.add_argument("--discovery", default=None)
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--screen-workers", type=int, default=4)
    a = ap.parse_args()
    root = Path(a.root).resolve()
    sys.path.insert(0, str(root))
    sys.path.insert(0, str(HERE))
    from mcf.research.generator import apply as AP
    from mcf.research.generator import data as D
    from mcf.research.generator import screen as S
    from mcf.research.generator import seeds as SD
    from mcf.research.generator.spec import CONTEXT, IND, ALL_IND, WINDOWS, display_name, what
    from mechanism import mechanism

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    logf = open(out / "run.log", "a")

    def log(*x):
        s = time.strftime("%H:%M:%S") + " " + " ".join(str(y) for y in x)
        print(s, flush=True)
        logf.write(s + "\n")
        logf.flush()

    t0 = time.time()
    P = D.load(workers=a.workers, log=log)
    log(f"panel: {P.n} rows, {P.n_days} sessions {P.days.min()}..{P.days.max()} ({time.time() - t0:.0f}s)")
    assert not any("2024-11-01" <= d <= "2025-02-28" for d in P.days), "locked block in panel"
    dt = spy_daytypes(root / "data" / "cache_hist" / "1Min")
    dt.to_csv(out / "spy_daytypes.csv", index=False)
    dmap = dict(zip(dt["date"], dt["daytype"]))
    day_type = np.array([dmap.get(d, "na") for d in P.days], dtype=object)
    log("SPY day types (panel sessions):", pd.Series(day_type).value_counts().to_dict())

    acct = AP.load_account()
    prior = {k: AP.spec_from_cfg(v) for k, v in acct["strategies"].items() if k.startswith("GEN-")}
    prior = {k: s for k, s in prior.items() if s is not None}
    avoid = S.tried_families() | {s.family() for s in prior.values()}
    seen = AP.registry_keys() | {s.key() for s in prior.values()}
    log(f"prior GEN {len(prior)}, avoided families {len(avoid)}, registry keys {len(seen)}")
    existing, not_checked = S.existing_keys(P, AP.SAMPLE_MONTHS, log=log)
    log(f"existing enabled lab setups (non-GEN) {len(existing)}; not checked {len(not_checked)}")
    sample_days = {d for d in P.days if d[:7] in AP.SAMPLE_MONTHS}
    sd_first = np.r_[True, P.sd[1:] != P.sd[:-1]]
    months_mask = np.zeros(int(P.sd.max()) + 1, bool)
    months_mask[P.sd[sd_first]] = np.isin(P.days[P.day[sd_first]], list(sample_days))
    prior_keys = {k: S.evaluate(P, s, keep_keys=True)["_keys"] for k, s in prior.items()}

    role = {k: v[0] for k, v in ALL_IND.items()}
    pool, batches, total_scored = [], [], 0
    pool_fams = set()
    for b in range(a.max_batches):
        seed = a.seed0 + b
        tb = time.time()
        qtab = S.quantile_table(P, seed=seed)
        seed_specs, seed_meta = [], {}
        if b == 0:
            disc = SD.load_discovery(a.discovery, fetch=False, log=log)
            seed_specs, _, seed_meta = SD.generate(disc, seen, avoid | pool_fams, log=log)
        specs, rej = S.generate(qtab, a.specs, seed, seen | set(seed_meta), avoid | pool_fams, log=log)
        specs = seed_specs + specs
        res = S.screen(P, specs, workers=a.screen_workers, log=lambda *x: None)
        total_scored += len(res)
        seen |= {s.key() for s in specs}
        ranked = S.rank(res)
        by_key = {s.key(): s for s in specs}
        t1 = [r for r in ranked if r["tier1"]]
        # one pick per family: best-first within the batch
        fam_seen, cand = set(), []
        for r in t1:
            f = by_key[r["key"]].family()
            if f in fam_seen or f in pool_fams:
                continue
            fam_seen.add(f)
            cand.append(r)
        before = len(pool)
        prior_plus = dict(prior_keys)
        prior_plus.update({p["pool_id"]: p["_keys"] for p in pool})
        picks = S._pick_pass(P, by_key, cand, 10 ** 6, existing, prior_plus, months_mask, [])
        skipped_ov = [r for r in cand if r.get("skipped_overlap")]
        for p in picks:
            if len(pool) >= a.target:
                break
            s = by_key[p["key"]]
            idx_keys = p.pop("_keys")
            # trade-level re-evaluation for the day-type split and robustness (same trade set as evaluate)
            o = f"{s.side}_{s.geom}"
            idx = S.first_rows(P.sd, S.spec_mask_idx(P, s))
            r = P.a["r_" + o][idx].astype(np.float64)
            ok = np.isfinite(r)
            idx, r = idx[ok], r[ok]
            day = P.day[idx]
            dtt = day_type[day]
            split = {k: dstats(r[dtt == k], day[dtt == k]) for k in ("up", "flat", "down")}
            split_valid = {k: dstats(r[(dtt == k) & (P.split[idx] == 1)], day[(dtt == k) & (P.split[idx] == 1)])
                           for k in ("up", "flat", "down")}
            mech = mechanism(s, role, set(CONTEXT))
            pid = f"POOL1222-{len(pool) + 1:03d}"
            e_up, e_fl, e_dn = (split[k]["exp_r"] for k in ("up", "flat", "down"))
            pool.append({
                "pool_id": pid, "batch": b + 1, "seed": seed, "key": p["key"], "spec": s.canon(),
                "display": display_name(s), "what": what(s), "family": s.family(), "side": s.side,
                "window": s.window, "window_hhmm": list(WINDOWS[s.window]), "geom": s.geom, "min_adv": s.min_adv,
                "seeded_from_lab": p["key"] in seed_meta,
                "screen": {k: p[k] for k in ("train", "valid", "all", "per_day", "per_day_valid", "per_day_median60",
                                             "exp_up", "exp_flat", "exp_down", "excess_train", "excess_valid",
                                             "tier1", "score") if k in p},
                "robust": robust(r, day),
                "daytype": split, "daytype_valid": split_valid,
                "down_day_only": bool((e_dn or -1) > 0 and (e_up is None or e_up <= 0) and (e_fl is None or e_fl <= 0)),
                "up_day_positive": bool((e_up or -1) > 0),
                "max_overlap": p["max_overlap"], "overlap_with": p["overlap_with"],
                "mechanism": mech, "_keys": idx_keys})
            pool_fams.add(s.family())
        new = len(pool) - before
        batches.append({"batch": b + 1, "seed": seed, "specs_scored": len(res), "seed_specs": len(seed_specs),
                        "rejected_before_screen": rej, "rankable": len(ranked), "tier1": len(t1),
                        "tier1_new_families": len(cand), "skipped_overlap": len(skipped_ov), "picked": new,
                        "pool_size": len(pool), "runtime_s": round(time.time() - tb)})
        log(f"batch {b + 1} seed {seed}: scored {len(res)}, rankable {len(ranked)}, tier1 {len(t1)}, "
            f"new-family tier1 {len(cand)}, overlap-skipped {len(skipped_ov)}, picked {new} -> pool {len(pool)} "
            f"({time.time() - tb:.0f}s)")
        save(out, pool, batches, total_scored, not_checked, len(existing), len(prior), P, a)
        if new == 0:
            log("stop: a batch with 0 new tier-1 picks after overlap (quality run out)")
            break
        if len(pool) >= a.target:
            log(f"stop: target {a.target} reached")
            break
    save(out, pool, batches, total_scored, not_checked, len(existing), len(prior), P, a, final=True)
    log(f"done: pool {len(pool)}, configurations scored {total_scored}, {time.time() - t0:.0f}s")


def save(out, pool, batches, total_scored, not_checked, n_exist, n_prior, P, a, final=False):
    rows = []
    for p in pool:
        sc, d = p["screen"], p["daytype"]
        row = {"pool_id": p["pool_id"], "display": p["display"], "side": p["side"], "window": p["window"],
               "geom": p["geom"], "min_adv": int(p["min_adv"]), "family": p["family"],
               "definition": " AND ".join(f"{c[0]} {c[1]} {c[2]:g}" for c in p["spec"]["conds"])
               + f" AND bar close {p['window_hhmm'][0]}-{p['window_hhmm'][1]}",
               "what": p["what"], "mechanism_class": p["mechanism"]["class"],
               "mechanism_quality": p["mechanism"]["quality"], "mechanism": p["mechanism"]["text"],
               "train_n": sc["train"]["n"], "train_exp_r": sc["train"]["exp_r"], "train_t": sc["train"]["t"],
               "valid_n": sc["valid"]["n"], "valid_exp_r": sc["valid"]["exp_r"], "valid_t": sc["valid"]["t"],
               "all_n": sc["all"]["n"], "all_exp_r": sc["all"]["exp_r"], "all_day_t": sc["all"]["t"],
               "all_win": sc["all"]["win"], "per_day": sc["per_day"], "per_day_median60": sc.get("per_day_median60"),
               "excess_train": sc["excess_train"], "excess_valid": sc["excess_valid"], "score": sc["score"],
               "avg_wo_best_day": p["robust"].get("avg_wo_best_day"),
               "avg_wo_top2_days": p["robust"].get("avg_wo_top2_days"),
               "best_day_share": p["robust"].get("best_day_share")}
        for k in ("up", "flat", "down"):
            row[f"{k}_n"], row[f"{k}_exp_r"], row[f"{k}_day_t"] = d[k]["n"], d[k]["exp_r"], d[k]["t"]
        for k in ("up", "flat", "down"):
            row[f"valid_{k}_exp_r"] = p["daytype_valid"][k]["exp_r"]
        row.update({"up_day_positive": p["up_day_positive"], "down_day_only": p["down_day_only"],
                    "max_overlap": p["max_overlap"], "overlap_with": p["overlap_with"],
                    "seeded_from_lab": p["seeded_from_lab"], "batch": p["batch"], "seed": p["seed"],
                    "spec_key": p["key"], "spec_json": json.dumps(p["spec"], separators=(",", ":"))})
        rows.append(row)
    pd.DataFrame(rows).to_csv(out / "pool.csv", index=False)
    meta = {"configurations_scored": total_scored, "batches": batches, "pool_size": len(pool),
            "panel": {"rows": int(P.n), "sessions": int(P.n_days), "first": str(P.days.min()), "last": str(P.days.max()),
                      "train": "<= 2025-12-31", "valid": "2026-01-01 onward", "locked_block": "never read"},
            "existing_lab_setups_checked": n_exist, "existing_not_checked": not_checked, "prior_gen_setups": n_prior,
            "args": vars(a), "final": final,
            "note": "2-year screen (first qualifying bar per symbol-day, production-cost R, day-clustered t). Research "
                    "only: nothing seated, no config / assignments / ledger / registry writes. Educational only - "
                    "not financial advice."}
    (out / "pool_meta.json").write_text(json.dumps(meta, indent=1, default=str) + "\n")


if __name__ == "__main__":
    main()
