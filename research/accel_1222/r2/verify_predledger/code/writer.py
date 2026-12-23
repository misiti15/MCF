"""predledger writer: frozen, sha256-hashed predictions for every seated arena setup as of a date.
Educational only - not financial advice. Live (run 1) LR8 R after costs. Uses ONLY rows dated <= as_of.

    python3 -I writer.py --asof 2026-12-01 [--truth DIR] [--out DIR]
    -> <out>/<asof>.jsonl  (one row per setup, field `h` = sha256 of the canonical row without `h`)
       <out>/<asof>.manifest.json (n rows, sha256 over the ordered row hashes, source file hashes, code hash)

Hooks: P_deflated reads hooks/deflated.csv (setup,score) if present; P_rate reads hooks/activerate.csv
(setup,asof,pred_rate) if present, else the built-in placeholder (own rate shrunk to family x side mean, k=5).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
TRUTH = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/accel/truth"
SCHEMA = "predledger/v1"
GY = "graveyard"
ARENA_START = "2026-12-02"
MIN_ACT_REC = 3
PRIOR_K = 5.0


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def canon(d: dict) -> bytes:
    return json.dumps(d, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def rnd(x, k=6):
    if x is None:
        return None
    x = float(x)
    return None if not math.isfinite(x) else round(x, k)


def load(truth_dir: str):
    ss = pd.read_csv(os.path.join(truth_dir, "setup_sessions.csv"))
    tr = pd.read_csv(os.path.join(truth_dir, "trades.csv"), usecols=["account", "setup", "family", "side", "date", "r"])
    return ss, tr


def icc_rho(tr: pd.DataFrame) -> float:
    """Pooled one-way ANOVA intra-session correlation of trade R within setup-days (setups demeaned)."""
    t = tr[["setup", "date", "r"]].copy()
    t["r"] = t["r"] - t.groupby("setup")["r"].transform("mean")
    g = t.groupby(["setup", "date"])["r"]
    m = g.transform("mean")
    n_i = g.size()
    k, N = len(n_i), len(t)
    if k < 3 or N - k < 3:
        return 0.0
    ssw = float(((t["r"] - m) ** 2).sum())
    means = g.mean()
    ssb = float((n_i * means ** 2).sum())
    msb, msw = ssb / (k - 1), ssw / (N - k)
    n0 = (N - (n_i ** 2).sum() / N) / (k - 1)
    rho = (msb - msw) / (msb + (n0 - 1) * msw) if msb + (n0 - 1) * msw > 0 else 0.0
    return float(min(max(rho, 0.0), 0.5))


def setup_stats(g: pd.DataFrame, rho: float) -> dict:
    d = g.groupby("date")["r"].agg(["sum", "size"]).sort_values("sum", ascending=False)
    n, tot, act = int(d["size"].sum()), float(d["sum"].sum()), len(d)
    avg = tot / n
    wo1 = (tot - d["sum"].iat[0]) / (n - d["size"].iat[0]) if act > 1 else float("nan")
    means = (d["sum"] / d["size"]).to_numpy()
    if act > 2 and means.std(ddof=1) > 0:
        dayt = means.mean() / (means.std(ddof=1) / math.sqrt(act))
    else:
        dayt = 0.0
    s2 = float(g["r"].var(ddof=1)) if n > 1 else float("nan")
    mbar = n / act
    de = 1 + (mbar - 1) * rho
    crt = avg / math.sqrt(s2 / n * de) if n > 1 and s2 > 0 else float("nan")
    return {"trades": n, "active": act, "avg": avg, "wo1": wo1, "dayt": dayt, "crt": crt, "de": de,
            "shrunk": n / (n + 150) * avg + 150 / (n + 150) * -0.10}


def build(asof: str, ss: pd.DataFrame, tr: pd.DataFrame, hooks_dir: str | None = None) -> list[dict]:
    ss = ss[ss.date <= asof]
    tr = tr[tr.date <= asof]
    era = "arena" if asof >= "2026-12-01" else "pre_arena"   # 12-01 as-of predicts the first ARENA block
    nongy = ss[(ss.account != GY)]
    today = nongy[(nongy.date == asof) & (nongy.seated == 1)]
    universe = sorted(today.setup.unique())
    rho = icc_rho(tr)
    # active-rate placeholder: setup x date collapsed over non-GY accounts
    sd = nongy[nongy.seated == 1].groupby(["setup", "date"]).agg(family=("family", "first"), side=("side", "first")).reset_index()
    act_days = set(map(tuple, tr[["setup", "date"]].drop_duplicates().to_numpy()))
    sd["active"] = [((s, d) in act_days) for s, d in zip(sd.setup, sd.date)]
    per = sd.groupby("setup").agg(seat=("active", "size"), act=("active", "sum"), family=("family", "first"), side=("side", "first"))
    glob = per.act.sum() / max(per.seat.sum(), 1)
    fs = per.groupby(["family", "side"]).agg(seat=("seat", "sum"), act=("act", "sum"))
    side_m = per.groupby("side").agg(seat=("seat", "sum"), act=("act", "sum"))
    meta = today.groupby("setup").agg(family=("family", "first"), side=("side", "first"),
                                      accounts=("account", lambda a: ",".join(sorted(set(a)))))
    hook_def = hook_rate = None
    if hooks_dir and os.path.exists(os.path.join(hooks_dir, "deflated.csv")):
        hook_def = pd.read_csv(os.path.join(hooks_dir, "deflated.csv")).set_index("setup")["score"]
    if hooks_dir and os.path.exists(os.path.join(hooks_dir, "activerate.csv")):
        h = pd.read_csv(os.path.join(hooks_dir, "activerate.csv"))
        hook_rate = h[h.asof == asof].set_index("setup")["pred_rate"]
    trg = dict(tuple(tr.groupby("setup")))
    rows = []
    for s in universe:
        fam, side, accts = meta.loc[s, "family"], meta.loc[s, "side"], meta.loc[s, "accounts"]
        st = setup_stats(trg[s], rho) if s in trg else None
        rec_ok = st is not None and st["active"] >= MIN_ACT_REC
        # active-rate placeholder
        if (fam, side) in fs.index and fs.loc[(fam, side), "seat"] > 0:
            prior = fs.loc[(fam, side), "act"] / fs.loc[(fam, side), "seat"]
        elif side in side_m.index:
            prior = side_m.loc[side, "act"] / side_m.loc[side, "seat"]
        else:
            prior = glob
        seat = per.loc[s, "seat"] if s in per.index else 0
        act = per.loc[s, "act"] if s in per.index else 0
        rate = (act + PRIOR_K * prior) / (seat + PRIOR_K)
        rate_src = "placeholder_own_shrunk_famside_k5"
        if hook_rate is not None and s in hook_rate.index:
            rate, rate_src = float(hook_rate.loc[s]), "hook_activerate"
        row = {
            "schema": SCHEMA, "asof": asof, "era": era, "setup": s, "family": fam, "side": side, "accounts": accts,
            "seat_sessions_to_date": int(seat), "active_to_date": int(st["active"]) if st else 0,
            "trades_to_date": int(st["trades"]) if st else 0, "rho_pooled": rnd(rho, 4),
            "P_avg": rnd(st["avg"]) if rec_ok else None,
            "P_wo1": rnd(st["wo1"]) if rec_ok else None,
            "P_dayt": rnd(st["dayt"]) if rec_ok else None,
            "P_crt": rnd(st["crt"]) if rec_ok else None,
            "design_effect": rnd(st["de"], 4) if rec_ok else None,
            "P_shrunk": rnd(st["shrunk"]) if rec_ok else None,
            "P_flag": (int(st["avg"] <= 0 and (st["wo1"] <= 0 if math.isfinite(st["wo1"]) else True)) if rec_ok else None),
            "P_short": int(side == "short"),
            "P_deflated": rnd(hook_def.loc[s]) if hook_def is not None and s in hook_def.index else None,
            "P_rate": rnd(rate), "P_rate_src": rate_src,
            "source": "Live run 1, LR8 R after costs, rows dated <= asof",
        }
        row["h"] = sha(canon(row))
        rows.append(row)
    return rows


def write(asof: str, rows: list[dict], out: str, src_hashes: dict) -> dict:
    os.makedirs(out, exist_ok=True)
    p = os.path.join(out, f"{asof}.jsonl")
    with open(p, "w") as f:
        for r in rows:
            f.write(canon(r).decode() + "\n")
    man = {"schema": SCHEMA, "asof": asof, "n": len(rows),
           "rows_sha256": sha("".join(r["h"] for r in rows).encode()),
           "file_sha256": sha(open(p, "rb").read()),
           "code_sha256": sha(open(os.path.abspath(__file__), "rb").read()),
           "inputs": src_hashes}
    with open(os.path.join(out, f"{asof}.manifest.json"), "w") as f:
        json.dump(man, f, indent=1, sort_keys=True)
    return man


def verify(path: str) -> bool:
    ok = True
    for line in open(path):
        r = json.loads(line)
        h = r.pop("h")
        ok &= sha(canon(r)) == h
    return ok


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--asof", required=True, nargs="+")
    ap.add_argument("--truth", default=TRUTH)
    ap.add_argument("--out", default=os.path.join(HERE, "ledger"))
    ap.add_argument("--hooks", default=os.path.join(HERE, "hooks"))
    a = ap.parse_args()
    ss, tr = load(a.truth)
    src = {n: sha(open(os.path.join(a.truth, n), "rb").read())[:16] for n in ("setup_sessions.csv", "trades.csv")}
    for d in a.asof:
        m = write(d, build(d, ss, tr, a.hooks), a.out, src)
        print(d, m["n"], m["rows_sha256"][:16])
