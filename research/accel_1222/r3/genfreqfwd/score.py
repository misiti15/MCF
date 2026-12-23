"""genfreqfwd scorer (PREREG.md). Joins frozen genfreq/v1 ledger rows to the Live record of GEN setups seated after
the ledger was published. Educational only - not financial advice. Live run 1, LR8 R after costs.

    python3 score.py --ledger ledger/genfreq-2026-12-22.jsonl --pub publications.json \
        --seats <adapter out>/seat_sessions.csv --trades <adapter out>/trades.csv --eval 2026-12-31 \
        --prior-seated inputs/seated_by_1221.txt --out scores/ [--history scores/history.jsonl]

publications.json: [{"file_sha256": "...", "published": "YYYY-MM-DD", "where": "commit <sha> / brief line"}]
A ledger file with no publication entry scores nothing (not out-of-time).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

CAL = ["2026-12-31", "2027-01-11", "2027-01-21", "2027-02-01", "2027-02-10", "2027-02-22", "2027-03-03",
       "2027-03-12", "2027-03-23", "2027-03-31"]
FINAL_BY = "2027-03-31"
CAP, MIN_SEAT, MIN_SEAT_SENS = 20, 7, 3
N_MIN, G_MIN, N_INSUFF = 30, 20, 20
RARE, FREQ = 0.15, 0.40
B, SEED = 2000, 20261223


def canon(d):
    return json.dumps(d, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def name_sig(name):
    """Order-independent match key; a copy (NM- prefix, -WBn / -FD suffix) matches its parent's frozen row."""
    name = re.sub(r"^NM\d*-", "", name)
    name = re.sub(r"-(WB\d+|FD)$", "", name)
    suf = name.split("-", 3)[3] if name.startswith("GEN-") else name
    return "|".join(sorted(suf.split("-")))


def load_ledgers(paths, pubs):
    rows, bad = [], 0
    for p in paths:
        fsha = hashlib.sha256(open(p, "rb").read()).hexdigest()
        pub = next((x for x in pubs if x["file_sha256"] == fsha), None)
        for line in open(p):
            r = json.loads(line)
            h = r.pop("h")
            if hashlib.sha256(canon(r)).hexdigest() != h:
                bad += 1
                continue
            r["published"] = pub["published"] if pub else None
            r["file_sha256"] = fsha
            rows.append(r)
    return pd.DataFrame(rows), bad


def gboot(df, fn, groups="parent"):
    """Parent-group bootstrap: returns (point, lo, hi)."""
    pt = fn(df)
    gs = df[groups].unique()
    idx = {g: np.where(df[groups].values == g)[0] for g in gs}
    rng = np.random.default_rng(SEED)
    vals = []
    for _ in range(B):
        pick = rng.choice(gs, len(gs), replace=True)
        sub = df.iloc[np.concatenate([idx[g] for g in pick])]
        try:
            v = fn(sub)
        except Exception:
            continue
        if v is not None and np.isfinite(v):
            vals.append(v)
    if not vals:
        return pt, None, None
    return pt, float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))


def sp(d):
    return float(spearmanr(d.P_rate, d.rate).correlation) if d.rate.nunique() > 1 and d.P_rate.nunique() > 1 else np.nan


def slope(d):
    x, y = d.P_rate.values, d.rate.values
    return float(np.polyfit(x, y, 1)[0]) if np.std(x) > 0 else np.nan


def mae_diff(d):
    return float((d.P_rate - d.rate).abs().mean() - (d.B_fs - d.rate).abs().mean())


def score(L, seats, trades, prior, ev, start="2026-12-22"):
    seats = seats[(seats.seated == 1) & (seats.date <= ev)]
    trades = trades[trades.date <= ev]
    gen = seats[seats.setup.str.startswith("GEN")]
    first = gen.groupby("setup").date.min()
    newgen = first[(first >= start) & (~first.index.isin(prior))]
    fwd = L   # EXIST setups are in `prior`, so only their future copies (-WBn/-FD/NM-) can match an EXIST row
    by_sig = {s: g.sort_values("published", na_position="last").iloc[0] for s, g in fwd.groupby("name_sig")}
    out, unmatched, unpub = [], [], []
    for s, d0 in newgen.items():
        r = by_sig.get(name_sig(s))
        if r is None:
            unmatched.append(s); continue
        if r["published"] is None or r["published"] >= d0:
            unpub.append(s); continue
        g = gen[(gen.setup == s) & (gen.date > r["published"]) & (gen.date >= d0)].sort_values("date").head(CAP)
        if len(g) == 0:
            continue
        t = trades[(trades.setup == s) & (trades.date >= g.date.min())]
        day = t.groupby("date").r.sum()
        n_t = len(t)
        wo1 = (day.sum() - day.max()) / (n_t - (t.date == day.idxmax()).sum()) if len(day) > 1 else np.nan
        out.append({"setup": s, "is_copy": int(name_sig(s) != name_sig(s.split("-WB")[0]) or s.endswith(("-FD",)) or "-WB" in s), "candidate": r["candidate"], "cohort": r["cohort"], "dr_src": r["dr_src"],
                    "parent": r["parent"], "side": r["side"], "P_rate": r["P_rate"], "P_tpad": r["P_tpad"],
                    "B_fs": r["B_fs"], "first_seat": d0, "win_start": g.date.min(), "S": len(g),
                    "A": int(g.active.sum()), "T": int(g.trades.sum()), "fwd_trades": n_t,
                    "fwd_avg": t.r.mean() if n_t else np.nan, "fwd_wo1": wo1,
                    "fwd_active_all": int(t.date.nunique())})
    D = pd.DataFrame(out)
    res = {"eval": ev, "new_gen_seated": int(len(newgen)), "unmatched_no_row": unmatched,
           "seated_before_publication": unpub, "n_rows_seen": int(len(D))}
    if D.empty:
        res["status"] = "NO_DATA"; return res, D
    D["rate"] = D.A / D.S
    prim = D[D.S >= MIN_SEAT].copy()
    res["n_primary"], res["groups_primary"] = int(len(prim)), int(prim.parent.nunique())
    res["dropped_lt7_seat"] = {"n": int((D.S < MIN_SEAT).sum()),
                               "mean_P_rate": float(D[D.S < MIN_SEAT].P_rate.mean()) if (D.S < MIN_SEAT).any() else None}
    res["status"] = "FINAL" if (len(prim) >= N_MIN and prim.parent.nunique() >= G_MIN) else (
        "INSUFFICIENT" if ev >= FINAL_BY and len(prim) < N_INSUFF else ("FINAL" if ev >= FINAL_BY else "INTERIM"))

    def metrics(d):
        m = {"n": int(len(d)), "groups": int(d.parent.nunique()), "mean_rate": float(d.rate.mean()),
             "mean_bias": float((d.P_rate - d.rate).mean())}
        if len(d) >= 5:
            m["spearman"] = gboot(d, sp); m["slope"] = gboot(d, slope); m["mae_minus_Bfs"] = gboot(d, mae_diff)
            m["mae"] = float((d.P_rate - d.rate).abs().mean()); m["mae_Bfs"] = float((d.B_fs - d.rate).abs().mean())
        rare, freq = d[d.rate < RARE], d[d.rate >= FREQ]
        m["rare_pred_freq"] = [int((rare.P_rate >= FREQ).sum()), int(len(rare))]
        m["freq_pred_rare"] = [int((freq.P_rate < RARE).sum()), int(len(freq))]
        if len(d) >= 10:
            q = pd.qcut(d.P_rate.rank(method="first"), 5, labels=False)
            m["calib_bins"] = d.groupby(q).agg(pred=("P_rate", "mean"), actual=("rate", "mean"), n=("rate", "size")).round(3).to_dict("records")
        return m

    res["primary"] = metrics(prim)
    p = res["primary"]
    if "spearman" in p and p["spearman"][1] is not None:
        res["firm_bar"] = {"F1": bool(p["spearman"][0] >= 0.40 and p["spearman"][1] > 0),
                           "F2": bool(p["slope"][1] <= 1 <= p["slope"][2]),
                           "F3": bool(p["mae_minus_Bfs"][0] < 0 and p["mae_minus_Bfs"][2] < 0)}
        res["firm_bar"]["all"] = all(res["firm_bar"].values()) and res["status"] == "FINAL"
    res["sensitivity_ge3"] = metrics(D[D.S >= MIN_SEAT_SENS])
    res["by_dr_src"] = {k: metrics(g) for k, g in prim.groupby("dr_src")}
    res["by_side"] = {k: metrics(g) for k, g in prim.groupby("side")}
    # S1 trades per active day
    tp = prim[(prim.A >= 3) & prim.P_tpad.notna()].copy()
    if len(tp) >= 5:
        tp["log_t"], tp["log_p"] = np.log(tp["T"] / tp.A), np.log(tp.P_tpad)
        res["S1_tpad"] = {"n": int(len(tp)), "spearman": float(spearmanr(tp.log_p, tp.log_t).correlation),
                          "mae_log": float((tp.log_p - tp.log_t).abs().mean()), "bias_log": float((tp.log_p - tp.log_t).mean())}
    # S2 quality neutrality and S3 reps arrivals
    if len(prim) >= 6:
        med = prim.P_rate.median()
        prim["half"] = np.where(prim.P_rate > med, "high", "low")
        q = prim[prim.fwd_trades >= 10].copy()
        if q.half.nunique() == 2 and len(q) >= 6:
            def dmean(d):
                a, b = d[d.half == "high"].fwd_avg, d[d.half == "low"].fwd_avg
                return float(a.mean() - b.mean()) if len(a) and len(b) else np.nan
            def dbad(d):
                bad = (d.fwd_avg <= 0) & ((d.fwd_wo1 <= 0) | d.fwd_wo1.isna())
                return float(bad[d.half == "high"].mean() - bad[d.half == "low"].mean())
            x = gboot(q, dmean)
            res["S2_quality"] = {"n": int(len(q)), "avgR_high_minus_low": x,
                                 "inside_pm005": bool(x[1] is not None and -0.05 <= x[1] and x[2] <= 0.05),
                                 "fwdBAD_high_minus_low": gboot(q, dbad)}
        reps = (prim.fwd_active_all >= 15) & (prim.fwd_trades >= 30)
        res["S3_reps_per_seat_week"] = {h: float(reps[prim.half == h].sum() / (prim[prim.half == h].S.sum() / 5))
                                        for h in ("high", "low")}
    # S5 blocks by window start
    cal = [c for c in CAL if c <= max(ev, CAL[0])]
    prim["block"] = [next((c for c in CAL if w <= c), "after") for w in prim.win_start]
    res["S5_blocks"] = {b: {"n": int(len(g)), "spearman": sp(g) if len(g) >= 5 else None} for b, g in prim.groupby("block")}
    return res, D


def exist_desc(L, seats, ev):
    """Secondary EXIST cohort (never counts toward the bar): forward rate from 12-22 vs P_rate."""
    e = L[L.cohort == "EXIST"].set_index("candidate")
    s = seats[(seats.seated == 1) & (seats.date <= ev) & (seats.date >= "2026-12-22") & seats.setup.isin(e.index)]
    g = s.groupby("setup").agg(S=("active", "size"), A=("active", "sum"))
    g = g[g.S >= 3]
    if len(g) < 5:
        return {"n": int(len(g))}
    g["rate"] = g.A / g.S
    g["P_rate"] = e.loc[g.index, "P_rate"].values
    return {"n": int(len(g)), "spearman": float(spearmanr(g.P_rate, g.rate).correlation),
            "mean_bias": float((g.P_rate - g.rate).mean())}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--ledger", nargs="+", required=True)
    ap.add_argument("--pub", required=True)
    ap.add_argument("--seats", required=True)
    ap.add_argument("--trades", required=True)
    ap.add_argument("--prior-seated", required=True)
    ap.add_argument("--eval", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--history")
    ap.add_argument("--start", default="2026-12-22", help="first-seat cutoff (mechanics tests only)")
    a = ap.parse_args()
    pubs = json.load(open(a.pub)) if os.path.exists(a.pub) else []
    L, bad = load_ledgers(a.ledger, pubs)
    prior = set(open(a.prior_seated).read().split())
    seats, trades = pd.read_csv(a.seats), pd.read_csv(a.trades)
    hist = [json.loads(x) for x in open(a.history)] if a.history and os.path.exists(a.history) else []
    res, D = score(L, seats, trades, prior, a.eval, a.start)
    if any(h.get("status") == "FINAL" for h in hist) and res.get("status") == "FINAL":
        res["status"] = "POST_FINAL_DESCRIPTIVE"     # the bar is evaluated once
        res.pop("firm_bar", None)
    res["bad_row_hashes"], res["exist_secondary"] = bad, exist_desc(L, seats, a.eval)
    res["label"] = "Live run 1, LR8 after costs; predictor = 2-year screen frequency + frozen offset. Educational only - not financial advice."
    os.makedirs(a.out, exist_ok=True)
    json.dump(res, open(os.path.join(a.out, f"score-{a.eval}.json"), "w"), indent=1, default=str)
    D.to_csv(os.path.join(a.out, f"rows-{a.eval}.csv"), index=False)
    if a.history:
        with open(a.history, "a") as f:
            f.write(json.dumps({"eval": a.eval, "status": res["status"], "n": res.get("n_primary", 0)}) + "\n")
    print(json.dumps({k: res.get(k) for k in ("eval", "status", "n_primary", "groups_primary", "firm_bar")}, default=str))
