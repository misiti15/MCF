"""predledger scorer: joins frozen ledger rows to the forward Live R earned in the next non-overlapping block.
Educational only - not financial advice. Live (run 1) LR8 R after costs. Rules fixed in PREREG.md.

    python3 -I score.py --blocks 2026-10-12 ... [--len 7] -> results.json, block_rows.csv
"""
from __future__ import annotations

import argparse
import json
import math
import os

import numpy as np
import pandas as pd

import writer

HERE = os.path.dirname(os.path.abspath(__file__))
R_PRED = ["P_avg", "P_wo1", "P_dayt", "P_crt", "P_shrunk", "P_flag", "P_short", "P_deflated"]
SIGN = {"P_flag": -1}          # all others: higher predictor -> expected better forward R
NB = int(os.environ.get("NB", 1000))
SEED = 20261222


def spearman(x, y):
    x, y = pd.Series(x).rank().to_numpy(), pd.Series(y).rank().to_numpy()
    if len(x) < 4 or x.std() == 0 or y.std() == 0:
        return float("nan")
    return float(np.corrcoef(x, y)[0, 1])


def auc_bad(pred, bad, sign):
    """P(score of a forward-BAD setup is 'worse' than a not-BAD one); 0.5 = no skill. 'worse' = lower sign*pred."""
    s = sign * np.asarray(pred, float)
    b = np.asarray(bad, bool)
    pos, neg = s[b], s[~b]
    if len(pos) == 0 or len(neg) == 0:
        return float("nan")
    r = pd.Series(np.concatenate([pos, neg])).rank().to_numpy()
    # AUC that BAD has LOWER score
    u = r[:len(pos)].sum() - len(pos) * (len(pos) + 1) / 2
    return float(1 - u / (len(pos) * len(neg)))


def wilson(k, n, z=1.96):
    if n == 0:
        return [float("nan")] * 2
    p = k / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return [round(c - h, 3), round(c + h, 3)]


def fwd_outcomes(tr_blk: pd.DataFrame) -> pd.DataFrame:
    rows = {}
    for s, g in tr_blk.groupby("setup"):
        d = g.groupby("date")["r"].agg(["sum", "size"]).sort_values("sum", ascending=False)
        n, tot = int(d["size"].sum()), float(d["sum"].sum())
        wo1 = (tot - d["sum"].iat[0]) / (n - d["size"].iat[0]) if len(d) > 1 else float("nan")
        rows[s] = {"f_trades": n, "f_active": len(d), "f_avg": tot / n, "f_wo1": wo1}
    return pd.DataFrame.from_dict(rows, orient="index")


def seated_fwd(ss_blk: pd.DataFrame, tr_blk: pd.DataFrame) -> pd.DataFrame:
    s = ss_blk[(ss_blk.account != writer.GY) & (ss_blk.seated == 1)][["setup", "date"]].drop_duplicates()
    act = set(map(tuple, tr_blk[["setup", "date"]].drop_duplicates().to_numpy()))
    s["a"] = [(a, b) in act for a, b in zip(s.setup, s.date)]
    return s.groupby("setup").agg(f_seat=("a", "size"), f_act_seated=("a", "sum"))


def block_frame(led: pd.DataFrame, tr_blk, ss_blk):
    fo = fwd_outcomes(tr_blk)
    fs = seated_fwd(ss_blk, tr_blk)
    df = led.set_index("setup").join(fo).join(fs)
    df["scored_R"] = (df.f_active >= 3) & (df.f_trades >= 5)
    df["f_bad"] = (df.f_avg <= 0) & ((df.f_wo1 <= 0) | df.f_wo1.isna())
    df["f_rate"] = df.f_act_seated / df.f_seat
    df["scored_rate"] = df.f_seat >= 3
    return df


def metrics_R(df, p):
    sub = df[df.scored_R & df[p].notna()]
    if len(sub) < 8:
        return None
    sign = SIGN.get(p, 1)
    x = sub[p].astype(float).to_numpy()
    out = {"n": int(len(sub)), "n_fbad": int(sub.f_bad.sum()), "n_fnotbad": int((~sub.f_bad).sum()),
           "rho": spearman(sign * x, sub.f_avg), "auc_bad": auc_bad(x, sub.f_bad, sign)}
    if p == "P_flag":
        worst = sub[p] == 1
    else:
        cut = np.nanquantile(sign * x, 1 / 3)
        worst = pd.Series(sign * x <= cut, index=sub.index)
    nb = ~sub.f_bad
    out["wrongflag_notbad"] = [int((worst & nb).sum()), int(nb.sum())]
    out["wrongflag_ci"] = wilson(int((worst & nb).sum()), int(nb.sum()))
    out["catch_bad"] = [int((worst & sub.f_bad).sum()), int(sub.f_bad.sum())]
    return out


def boot_block(led, tr_blk, ss_blk, preds, rng):
    """Setup bootstrap and day bootstrap of rho / auc for each predictor in one block."""
    df = block_frame(led, tr_blk, ss_blk)
    res = {p: {"rho_s": [], "auc_s": [], "rho_d": [], "auc_d": []} for p in preds}
    base = {p: df[df.scored_R & df[p].notna()] for p in preds}
    base_led = {p: led.set_index("setup")[[p]].dropna() for p in preds}
    for _ in range(NB):
        for p in preds:
            sub = base[p]
            if len(sub) < 8:
                continue
            i = rng.integers(0, len(sub), len(sub))
            b = sub.iloc[i]
            sg = SIGN.get(p, 1)
            res[p]["rho_s"].append(spearman(sg * b[p].astype(float), b.f_avg))
            res[p]["auc_s"].append(auc_bad(b[p].astype(float), b.f_bad, sg))
    # day bootstrap, vectorised: setup x day matrices of R sum and trade count; a draw picks days with replacement
    days = sorted(tr_blk.date.unique())
    S = tr_blk.pivot_table(index="setup", columns="date", values="r", aggfunc="sum").reindex(columns=days).fillna(0.0)
    C = tr_blk.pivot_table(index="setup", columns="date", values="r", aggfunc="size").reindex(columns=days).fillna(0)
    Sv, Cv = S.to_numpy(), C.to_numpy()
    for _ in range(NB):
        k = rng.integers(0, len(days), len(days))
        s_, c_ = Sv[:, k], Cv[:, k]
        n = c_.sum(1); tot = s_.sum(1); act = (c_ > 0).sum(1)
        s_m = np.where(c_ > 0, s_, -np.inf); j = s_m.argmax(1); r_ = np.arange(len(j))
        nb, sb_ = n - c_[r_, j], tot - s_[r_, j]
        with np.errstate(invalid="ignore", divide="ignore"):
            favg = tot / n
            fwo1 = np.where((act > 1) & (nb > 0), sb_ / nb, np.nan)
        fo = pd.DataFrame({"f_avg": favg, "f_wo1": fwo1, "ok": (act >= 3) & (n >= 5)}, index=S.index)
        fo["f_bad"] = (fo.f_avg <= 0) & ((fo.f_wo1 <= 0) | fo.f_wo1.isna())
        for p in preds:
            sub = base_led[p].join(fo[fo.ok], how="inner")
            if len(sub) < 8:
                continue
            sg = SIGN.get(p, 1)
            res[p]["rho_d"].append(spearman(sg * sub[p].astype(float), sub.f_avg))
            res[p]["auc_d"].append(auc_bad(sub[p].astype(float), sub.f_bad, sg))
    return res


def ci(v):
    v = [x for x in v if x == x]
    return [round(float(np.quantile(v, .025)), 3), round(float(np.quantile(v, .975)), 3)] if len(v) > 20 else None


def rate_metrics(df):
    sub = df[df.scored_rate & df.P_rate.notna()]
    if len(sub) < 8:
        return None
    g = float(sub.f_rate.mean())  # oracle-ish global baseline (uses forward mean) -> conservative comparison
    q = pd.qcut(sub.P_rate.rank(method="first"), 5, labels=False)
    cal = sub.groupby(q).agg(pred=("P_rate", "mean"), real=("f_rate", "mean"), n=("f_rate", "size")).round(3)
    return {"n": int(len(sub)), "rho": spearman(sub.P_rate, sub.f_rate),
            "mae": float((sub.P_rate - sub.f_rate).abs().mean()),
            "mae_global_fwdmean": float((g - sub.f_rate).abs().mean()),
            "bias_pred_minus_real": float((sub.P_rate - sub.f_rate).mean()),
            "calib_quintiles": cal.reset_index(drop=True).to_dict(orient="records")}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--blocks", nargs="+", required=True)
    ap.add_argument("--len", type=int, default=7)
    ap.add_argument("--ledger", default=os.path.join(HERE, "ledger"))
    ap.add_argument("--out", default=os.path.join(HERE, "results.json"))
    a = ap.parse_args()
    ss, tr = writer.load(writer.TRUTH)
    sessions = sorted(ss.date.unique())
    rng = np.random.default_rng(SEED)
    results, allrows, dayboot = {"blocks": {}, "pooled": {}}, [], {}
    for asof in a.blocks:
        assert writer.verify(os.path.join(a.ledger, f"{asof}.jsonl")), f"hash mismatch {asof}"
        led = pd.read_json(os.path.join(a.ledger, f"{asof}.jsonl"), lines=True)
        i = sessions.index(asof)
        fwd = sessions[i + 1:i + 1 + a.len]
        assert len(fwd) == a.len
        tr_blk, ss_blk = tr[tr.date.isin(fwd)], ss[ss.date.isin(fwd)]
        df = block_frame(led, tr_blk, ss_blk)
        df["block"] = asof
        allrows.append(df.reset_index())
        preds = [p for p in R_PRED if led[p].notna().any()]
        bt = boot_block(led, tr_blk, ss_blk, preds, rng)
        blk = {"era": led.era.iat[0], "fwd": [fwd[0], fwd[-1]], "n_ledger": int(len(led)),
               "n_scored_R": int(df.scored_R.sum()), "fbad_share": round(float(df[df.scored_R].f_bad.mean()), 3),
               "pred": {}}
        for p in preds:
            m = metrics_R(df, p)
            if m is None:
                continue
            m.update({"rho_ci_setup": ci(bt[p]["rho_s"]), "rho_ci_day": ci(bt[p]["rho_d"]),
                      "auc_ci_setup": ci(bt[p]["auc_s"]), "auc_ci_day": ci(bt[p]["auc_d"])})
            blk["pred"][p] = {k: (round(v, 3) if isinstance(v, float) else v) for k, v in m.items()}
        blk["P_rate"] = rate_metrics(df)
        results["blocks"][asof] = blk
        dayboot[asof] = {p: (bt[p]["rho_d"], bt[p]["auc_d"], blk["pred"][p]["n"]) for p in blk["pred"]}
        print(asof, blk["era"], blk["n_scored_R"], blk["fbad_share"],
              {p: (v["rho"], v["auc_bad"]) for p, v in blk["pred"].items()})
    rows = pd.concat(allrows)
    rows.to_csv(os.path.join(HERE, "block_rows.csv"), index=False)
    # pooled by era: weighted mean rho (w = n-3), CI by setup-cluster bootstrap across blocks + day bootstrap
    for era in ("pre_arena", "arena"):
        blks = [b for b in a.blocks if results["blocks"][b]["era"] == era]
        pe = {}
        for p in R_PRED:
            per = [(results["blocks"][b]["pred"][p]["rho"], results["blocks"][b]["pred"][p]["n"],
                    results["blocks"][b]["pred"][p]["auc_bad"]) for b in blks if p in results["blocks"][b]["pred"]]
            if not per:
                continue
            w = np.array([n - 3 for _, n, _ in per], float)
            rho = float(np.sum(w * [r for r, _, _ in per]) / w.sum())
            auc = float(np.sum(w * [x for _, _, x in per]) / w.sum())
            sub = rows[(rows.block.isin(blks)) & rows.scored_R & rows[p].notna()]
            ids = sub.setup.unique()
            bs, ba = [], []
            sg = SIGN.get(p, 1)
            for _ in range(NB):
                pick = rng.choice(ids, len(ids), replace=True)
                b = sub.set_index("setup").loc[pick].reset_index()
                rr, aa, ww = [], [], []
                for bl, g in b.groupby("block"):
                    if len(g) < 8:
                        continue
                    rr.append(spearman(sg * g[p].astype(float), g.f_avg)); aa.append(auc_bad(g[p].astype(float), g.f_bad, sg)); ww.append(len(g) - 3)
                if ww:
                    bs.append(np.nansum(np.array(ww) * rr) / sum(ww)); ba.append(np.nansum(np.array(ww) * aa) / sum(ww))
            # day bootstrap pooled: blocks have disjoint days -> combine draw i of every block (weights n-3)
            db = [dayboot[b][p] for b in blks if p in dayboot.get(b, {})]
            L = min(len(x[0]) for x in db)
            wd = np.array([n - 3 for _, _, n in db], float)
            dr = [float(np.sum(wd * [x[0][i] for x in db]) / wd.sum()) for i in range(L)]
            da = [float(np.sum(wd * [x[1][i] for x in db]) / wd.sum()) for i in range(L)]
            signs = [int(np.sign(r)) for r, _, _ in per]
            pe[p] = {"blocks": len(per), "rho_pooled": round(rho, 3), "auc_pooled": round(auc, 3),
                     "rho_ci_setupcluster": ci(bs), "auc_ci_setupcluster": ci(ba),
                     "rho_ci_day": ci(dr), "auc_ci_day": ci(da), "block_signs": signs,
                     "block_rhos": [round(r, 3) for r, _, _ in per]}
        results["pooled"][era] = pe
    json.dump(results, open(a.out, "w"), indent=1, default=lambda o: None if (isinstance(o, float) and o != o) else o)


if __name__ == "__main__":
    main()
