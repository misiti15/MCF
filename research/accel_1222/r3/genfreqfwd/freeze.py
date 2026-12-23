"""genfreqfwd freeze: compute the pre-registered OFFSET / MAP / B_fs from Live data <= 2026-12-21 and write the
frozen, sha256-hashed genfreq/v1 ledger. Educational only - not financial advice.

    cd <this folder> && PYTHONPATH=_code python3 -I -c "import runpy,sys; sys.path[:0]=['_code','.']; runpy.run_path('freeze.py', run_name='__main__')"
or simply:  PYTHONPATH=_code python3 freeze.py
Inputs: ../../truth (setup_sessions.csv, verdicts.csv), ../../r2/activerate/gen_screen.csv, inputs/pool.csv,
inputs/roster_1222.csv. Output: ledger/genfreq-2026-12-22.jsonl + manifest, FROZEN.json.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import re
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "_code"))
from mcf.research.generator import spec as S  # noqa: E402  (code branch, commit in _code/COMMIT)

ACC = os.path.join(HERE, "..", "..")
TRUTH = os.path.join(ACC, "truth")
LAST = "2026-12-21"
ARENA0 = "2026-12-02"
SCHEMA = "genfreq/v1"
ASOF = "2026-12-22"           # predictions use data <= 12-21; written on 12-23 UTC before the 12-23 session
K_FS = 20.0


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def canon(d: dict) -> bytes:   # identical to r2/predledger/writer.canon
    return json.dumps(d, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def rnd(x, k=6):
    if x is None:
        return None
    x = float(x)
    return None if not math.isfinite(x) else round(x, k)


def logit(p):
    p = np.clip(p, 0.005, 0.995)
    return np.log(p / (1 - p))


def expit(z):
    return 1 / (1 + np.exp(-z))


def name_sig(name: str) -> str:
    """Order-independent match key: sorted tokens of the GEN name after GEN-<yymmdd>-<nn>-."""
    suf = name.split("-", 3)[3] if name.startswith("GEN-") else name
    return "|".join(sorted(suf.split("-")))


def parent_stem(name: str) -> str:
    n = re.sub(r"^NM\d*-", "", name)
    n = re.sub(r"-(WB\d+|FD|RQa-.*)$", "", n)
    return n


def spec_of(side, window, geom, min_adv, conds) -> S.Spec:
    return S.Spec(side, window, geom, float(min_adv), [tuple(c) for c in conds])


def main():
    ss = pd.read_csv(os.path.join(TRUTH, "setup_sessions.csv"))
    ss = ss[ss.date <= LAST]
    v = pd.read_csv(os.path.join(TRUTH, "verdicts.csv"))
    gs = pd.read_csv(os.path.join(ACC, "r2", "activerate", "gen_screen.csv"))
    pool = pd.read_csv(os.path.join(HERE, "inputs", "pool.csv"))
    roster = pd.read_csv(os.path.join(HERE, "inputs", "roster_1222.csv"))

    sd = ss.groupby(["setup", "date"]).agg(seated=("seated", "max"), active=("active", "max")).reset_index()
    sd = sd[sd.seated == 1]
    ar = sd[sd.date >= ARENA0].groupby("setup").agg(S=("active", "size"), A=("active", "sum"))
    ar["rate"] = ar.A / ar.S

    # 1. OFFSET
    g = gs.merge(ar, left_on="setup", right_index=True, how="inner")
    g = g[(g.S >= 5) & g.screen_day_rate.notna()]
    diff = g.rate - g.screen_day_rate
    OFFSET = float(np.median(diff))
    # 2. MAP logit(dr) ~ ln(per_day)
    m = gs[gs.screen_day_rate.notna() & (gs.screen_per_day > 0)]
    X = np.column_stack([np.ones(len(m)), np.log(m.screen_per_day.values)])
    y = logit(m.screen_day_rate.values)
    a, b = np.linalg.lstsq(X, y, rcond=None)[0]
    mapped = expit(a + b * np.log(m.screen_per_day.values))
    rng = np.random.default_rng(20261223)
    fold = rng.permutation(len(m)) % 5
    cv = np.empty(len(m))
    for f in range(5):
        tr_, te_ = fold != f, fold == f
        c = np.linalg.lstsq(X[tr_], y[tr_], rcond=None)[0]
        cv[te_] = expit(X[te_] @ c)
    from scipy.stats import spearmanr
    map_diag = {"n": int(len(m)), "a": float(a), "b": float(b),
                "spearman_in": float(spearmanr(mapped, m.screen_day_rate).correlation),
                "mae_in": float(np.abs(mapped - m.screen_day_rate).mean()),
                "spearman_cv5": float(spearmanr(cv, m.screen_day_rate).correlation),
                "mae_cv5": float(np.abs(cv - m.screen_day_rate).mean())}
    # 3. B_fs table: GEN window x side, ARENA window, shrunk to all-GEN ARENA rate (k = 20)
    win = dict(zip(gs.setup, gs.window))
    side = dict(zip(gs.setup, gs.side))
    ga = sd[(sd.date >= ARENA0) & sd.setup.str.startswith("GEN")].copy()
    ga["window"] = ga.setup.map(win)
    ga["side"] = ga.setup.map(side)
    n_nowin = int(ga.window.isna().sum())
    gall = float(ga.active.sum() / len(ga))
    t = ga.dropna(subset=["window"]).groupby(["window", "side"]).agg(S=("active", "size"), A=("active", "sum"))
    t["b_fs"] = (t.A + K_FS * gall) / (t.S + K_FS)
    BFS = {f"{w}|{s}": float(t.loc[(w, s), "b_fs"]) for w, s in t.index}

    def bfs(w, s):
        return BFS.get(f"{w}|{s}", gall)

    groups = dict(zip(v.setup, v.group))
    ever_seated = set(ss[ss.seated == 1].setup)
    seated_1222 = set(roster.setup)
    rows = []

    def mk(cohort, cand, name, sp, dr, dr_src, tpad, parent, extra):
        row = {"schema": SCHEMA, "asof": ASOF, "data_through": LAST, "cohort": cohort, "candidate": cand,
               "name": name, "name_sig": name_sig(name), "spec_key": sp.key(), "spec": sp.canon(),
               "side": sp.side, "window": sp.window, "geom": sp.geom, "family": f"GEN:{sp.window}:{sp.side}",
               "parent": parent, "dr": rnd(dr), "dr_src": dr_src, "offset": rnd(OFFSET),
               "P_rate": rnd(min(max(dr + OFFSET, 0.01), 0.99)), "P_tpad": rnd(tpad), "B_fs": rnd(bfs(sp.window, sp.side)),
               "source": "2-year screen frequency (no screen R) + level offset from Live run 1 <= 2026-12-21"}
        row.update(extra)
        row["h"] = sha(canon(row))
        rows.append(row)

    # POOL cohort (mapped day-rate)
    for _, r in pool.iterrows():
        sj = json.loads(r.spec_json)
        sp = spec_of(sj["side"], sj["window"], sj["geom"], sj["min_adv"], sj["conds"])
        nm = S.setup_name(sp, "2026-12-22", 0)
        dr = float(expit(a + b * math.log(r.per_day))) if r.per_day > 0 else 0.0
        mk("POOL", r.pool_id, nm, sp, dr, "mapped_per_day", r.per_day / dr if dr > 0 else None, nm.split("-", 3)[3],
           {"screen_all_n": int(r.all_n), "screen_per_day": rnd(r.per_day), "pool_batch": int(r.batch)})
    # gen_screen picks: UNSEATED (never seated by 12-22) and EXIST (seated 12-22)
    for _, r in gs.iterrows():
        if r.setup in seated_1222:
            coh = "EXIST"
        elif r.setup not in ever_seated:
            coh = "UNSEATED"
        else:
            continue   # seated earlier, not on 12-22: not in the forward roster
        sp = spec_of(r.side, r.window, r.geom, r.min_adv, json.loads(r.conds))
        tp = r.screen_n / r.screen_days if r.screen_days else None
        mk(coh, r.setup, r.setup, sp, float(r.screen_day_rate), "run_file_days", tp,
           parent_stem(groups.get(r.setup, r.setup)), {"run_file": r.run_file, "run_date": r.run_date})
    os.makedirs(os.path.join(HERE, "ledger"), exist_ok=True)
    p = os.path.join(HERE, "ledger", f"genfreq-{ASOF}.jsonl")
    with open(p, "w") as f:
        for r in rows:
            f.write(canon(r).decode() + "\n")
    src = {n: sha(open(x, "rb").read()) for n, x in [
        ("setup_sessions.csv", os.path.join(TRUTH, "setup_sessions.csv")),
        ("gen_screen.csv", os.path.join(ACC, "r2", "activerate", "gen_screen.csv")),
        ("pool.csv", os.path.join(HERE, "inputs", "pool.csv")),
        ("roster_1222.csv", os.path.join(HERE, "inputs", "roster_1222.csv"))]}
    man = {"schema": SCHEMA, "asof": ASOF, "n": len(rows),
           "by_cohort": pd.Series([r["cohort"] for r in rows]).value_counts().to_dict(),
           "rows_sha256": sha("".join(r["h"] for r in rows).encode()), "file_sha256": sha(open(p, "rb").read()),
           "code_sha256": sha(open(os.path.abspath(__file__), "rb").read()),
           "prereg_sha256": sha(open(os.path.join(HERE, "PREREG.md"), "rb").read()),
           "code_branch_commit": open(os.path.join(HERE, "_code", "COMMIT")).read().strip(), "inputs": src}
    json.dump(man, open(os.path.join(HERE, "ledger", f"genfreq-{ASOF}.manifest.json"), "w"), indent=1, sort_keys=True)
    sigs = pd.Series([r["name_sig"] for r in rows])
    frozen = {"OFFSET": OFFSET, "OFFSET_mean_info": float(diff.mean()), "OFFSET_n": int(len(g)),
              "OFFSET_iqr": [float(diff.quantile(.25)), float(diff.quantile(.75))],
              "MAP": map_diag, "B_fs_all_gen_arena": gall, "B_fs_table": BFS,
              "B_fs_cells": {f"{w}|{s}": int(t.loc[(w, s), "S"]) for w, s in t.index}, "B_fs_gen_rows_no_window": n_nowin,
              "name_sig_duplicates": int(sigs.duplicated().sum()), "manifest": man}
    json.dump(frozen, open(os.path.join(HERE, "FROZEN.json"), "w"), indent=1, sort_keys=True)
    print(json.dumps({k: frozen[k] for k in ("OFFSET", "OFFSET_mean_info", "OFFSET_n", "OFFSET_iqr", "MAP",
                                              "B_fs_all_gen_arena", "name_sig_duplicates")}, indent=1))
    print(man["by_cohort"], man["file_sha256"])


if __name__ == "__main__":
    main()
