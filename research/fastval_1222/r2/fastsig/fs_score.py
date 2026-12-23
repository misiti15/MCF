"""FASTSIG scoring: 12 configurations on calibration (scope all + clean), selection by the PREREG rule, and (with
`holdout`) the chosen configuration scored once on the hold-out. Educational only - not financial advice."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

import fs_post as FP

SM = FP.SM
HERE = FP.HERE
B = FP.B
CV = pd.read_csv(B / "tools/replay_aslive_cover.csv")


def fetch_missing(P):
    """Alpaca SIP quotes (GET only) for entry / flatten touch keys not on disk yet."""
    QD = FP.quote_table()
    e, x = FP.need_quotes(P)
    need = sorted({k for k in e + x if k not in QD})
    if not need:
        return 0
    sys.path.insert(0, str(FP.FV / "r1/vendors/scripts"))
    import fetch_quotes_lib as FQ  # noqa: E402  (keys from env, never printed)
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(8) as ex:
        rows = list(ex.map(FQ.get, need))
    df = pd.DataFrame(rows, columns=["symbol", "t", "bid", "ask", "bsz", "asz", "age_s"])
    p = HERE / "data/quotes_more.parquet"
    if p.exists():
        df = pd.concat([pd.read_parquet(p), df], ignore_index=True)
    df.to_parquet(p)
    return len(need)


def live_se():
    L = SM.load_live()
    out = {}
    for n, g in L.groupby("setup"):
        d = g.groupby("date").r.sum()
        k = g.groupby("date").size()
        # day-clustered SE of the per-trade mean
        m = g.r.mean()
        res = (g.r - m).groupby(g.date).sum()
        G = len(res)
        out[n] = float(np.sqrt((res ** 2).sum() * G / max(G - 1, 1)) / len(g)) if len(g) > 1 else np.nan
    return out


def extras(m, SE):
    ps = pd.DataFrame(m.get("per_setup") or [])
    if len(ps) and "mean_live" in ps:
        ok = ps[(ps.count_live >= SM.MIN_N) & (ps.count_pred >= SM.MIN_N)].copy()
        ok["se"] = ok.setup.map(SE) if "setup" in ok else np.nan
        big = ok[ok.mean_live.abs() > ok.se]
        m["sign_agree_gt1se"] = float((np.sign(big.mean_pred) == np.sign(big.mean_live)).mean()) if len(big) else None
        m["n_gt1se"] = int(len(big))
    return m


def variants(P0, QD, pool, allsig, book_label=None):
    out = {}
    base = {"P0": P0, "P1": P0.assign(r=P0.r - FP.CONST), "P2": FP.nbbo(P0, QD)}
    for pn, P in base.items():
        for t in (0, 1):
            X = FP.transplant(P, pool) if t else P
            if t and pn == "P1":      # tape fill replaces the constant on covered lots
                X = FP.transplant(P0, pool)
                X["r"] = np.where(X.tape, X.r, X.r - FP.CONST)
            if t and pn == "P2":      # tape fill replaces the NBBO entry on covered lots (flatten re-price kept)
                Y = FP.transplant(P0, pool)
                X = X.copy()
                X["r"] = np.where(Y.tape, P.r + P.side * (P.entry - Y.entry) / (P0.entry - P0.stop).abs(), P.r)
                X["tape"] = Y.tape.values
            if book_label:
                out[f"{pn}-T{t}-{book_label}"] = X
                continue
            for o in (0, 1):
                Z = FP.overlay(X, allsig, pool)[0] if o else X
                out[f"{pn}-T{t}-O{o}"] = Z
    return out


def per_setup_vs_replay(Z, which):
    R = pd.read_parquet(B / "tools/replay_aslive_pred.parquet")
    names = SM.setups_for(which)
    a = Z[Z.setup.isin(names)].groupby("setup").r.agg(["count", "mean"])
    b = R[R.setup.isin(names)].groupby("setup").r.agg(["count", "mean"])
    j = a.join(b, lsuffix="_fs", rsuffix="_replay", how="outer")
    j["abs_diff"] = (j.mean_fs - j.mean_replay).abs()
    return j


def main(which, runs="runs", label=None, cover=None, configs=None):
    P0 = FP.lots_from_runs(HERE / runs)
    P0 = P0[P0.setup.isin(SM.setups_for(which))].reset_index(drop=True)
    cv = CV if cover is None else cover
    print(which, "lone lots", len(P0), flush=True)
    n = fetch_missing(P0)
    print("quotes fetched", n, flush=True)
    QD = FP.quote_table()
    pool = pd.read_parquet(B / "_all_live.parquet")
    allsig = pd.read_parquet(HERE / "data/live_signals_allsetups.parquet")
    V = variants(P0, QD, pool, allsig, book_label=label)
    if configs:
        V = {k: v for k, v in V.items() if k in configs}
    SE = live_se()
    res = {}
    for k, Z in V.items():
        for scope in ("all", "clean"):
            m = SM.score(Z, cover=cv, which=which, scope=scope)
            res[f"{k}/{scope}"] = extras(m, SE)
        r = res[f"{k}/all"]
        print(k, "all", round(r["match"], 4), round(r["extra"], 4), round(r.get("r_bias", np.nan), 4),
              round(r.get("level_bias_trade_weighted", np.nan), 4), round(r.get("setup_level_bias", np.nan) or np.nan, 4),
              r.get("setup_pearson"), r.get("setup_sign_agree"), flush=True)
    cov = {k: float(Z.tape.mean()) for k, Z in V.items() if "tape" in Z}
    tk = [k for k in V if "-T1-" in k]
    tape_by_setup = V[tk[0]].groupby("setup").tape.mean().round(3).to_dict() if tk else {}
    vs = {k: per_setup_vs_replay(V[k], which).reset_index().to_dict("records") for k in V if k.startswith("P0-T0")}
    tag = f"{which}{'_' + label if label else ''}{'_' + runs if runs not in ('runs', 'runs_book') else ''}"
    json.dump({"scores": res, "tape_coverage": cov, "tape_by_setup": tape_by_setup, "vs_replay": vs,
               "note": "Educational only - not financial advice."},
              open(HERE / f"scores_{tag}.json", "w"), indent=1, default=str)
    for k, Z in V.items():
        Z.drop(columns=[c for c in ("entry_utc", "exit_utc") if c in Z]).to_parquet(HERE / f"pred/{tag}_{k}.parquet")
    return res


if __name__ == "__main__":
    (HERE / "pred").mkdir(exist_ok=True)
    a = sys.argv[1:]
    main(a[0], runs=a[1] if len(a) > 1 else "runs", label=a[2] if len(a) > 2 and a[2] != "-" else None,
         configs=a[3].split(",") if len(a) > 3 else None)
