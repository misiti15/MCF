"""Frozen stack post-process + scoring: FASTSIG lots (LR8) -> T2g re-clock (decision + 54.9 s) -> E3r borrow filter /
ETB what-if re-admission -> pricing VA (-0.036R) or Q1 (NBBO touch, VA fallback). Scored with baseline/score_method.
usage: post.py RUNS_DIR TAG [--fetch] [--noE]   Educational only - not financial advice."""
import glob, json, sys, time
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import fs_post as FP  # noqa: E402
SM = FP.SM; NY = FP.NY
HERE = FP.HERE; FV = FP.FV
LAG_G = 54.92171; CONST = 0.036


def whatifs_etb(runs, P):
    rows = []
    for f in sorted(glob.glob(str(Path(runs) / "*" / "20*" / "*.whatif.csv.gz"))):
        acc, day = f.split("/")[-3], f.split("/")[-2]
        try:
            w = pd.read_csv(f)
        except pd.errors.EmptyDataError:
            continue
        if not len(w):
            continue
        w = w[w.meta.fillna("").str.contains("not shortable|ETB", regex=True) & (w.side == -1)]
        for r in w.itertuples():
            rows.append(dict(setup=r.strategy, symbol=r.symbol, side=-1, signal_time=r.signal_time, entry_time=r.entry_time,
                             exit_time=r.exit_time, exit_reason=str(r.exit_reason), entry=r.entry, stop=r.stop, exit=r.exit,
                             shares=0, r_raw=r.r_multiple, account=acc, date=day))
    W = pd.DataFrame(rows)
    if not len(W):
        return W
    # cost: median LR8 cost of the setup's own lots with the same exit reason (whole run), else all lots
    med = P.groupby(["setup", "exit_reason"]).cost_r.median().to_dict(); allm = P.cost_r.median()
    W["r"] = W.r_raw - [med.get((s, e), allm) for s, e in zip(W.setup, W.exit_reason)]
    W["entry_utc"] = SM._utc(W.entry_time); W["exit_utc"] = SM._utc(W.exit_time)
    return W


def load(runs):
    P = FP.lots_from_runs(Path(runs))
    # r without costs for the what-if cost proxy
    rr = []
    for f in sorted(glob.glob(str(Path(runs) / "*" / "20*" / "*.trades.csv.gz"))):
        try:
            t = pd.read_csv(f, usecols=["date", "broker_order_id", "r_multiple", "pnl", "shares"])
        except (pd.errors.EmptyDataError, ValueError):
            continue
        rr.append(t)
    P["kind"] = "lot"
    P["r_raw"] = np.nan
    # r_raw = pnl / risk without costs (from the lot builder inputs)
    risk = (P.entry - P.stop).abs() * P.shares
    P["r_raw"] = P.r  # placeholder, replaced below
    return P


def borrow_tables(ext=False):
    B = pd.read_parquet(FV / "r2/polltape/data/borrow.parquet")
    snaps = sorted(B.snap.unique())
    BD = {(s, y): bool(sh == 1 and e == 1) for s, y, sh, e in zip(B.snap, B.symbol, B.shortable, B.easy_to_borrow)}
    E = pd.read_csv(HERE / "data/etb_dated_ext.csv") if ext else pd.read_csv(FV / "r1/livepath/etb_dated.csv")
    ETB = set(zip(E.day.astype(str).str[:10], E.symbol))
    return snaps, BD, ETB


def stack(P, W, pricing="VA", E3r=True, QD=None, ext=False):
    snaps, BD, ETB = borrow_tables(ext)
    X = pd.concat([P.assign(kind="lot"), W.assign(kind="etb_whatif")], ignore_index=True) if len(W) else P.assign(kind="lot")
    snap = X.date.map(lambda d: max([s for s in snaps if s <= d], default=None))
    ok = [None if s is None else BD.get((s, y)) for s, y in zip(snap, X.symbol)]
    X["borrow_ok"] = ok
    X["etb_dated"] = [(d, s) in ETB for d, s in zip(X.date, X.symbol)]
    if E3r:
        drop = (X.side == -1) & (X.borrow_ok.eq(False) | X.etb_dated)
        X = X[~drop]
        X = X[(X.kind == "lot") | X.borrow_ok.eq(True)]
    else:
        X = X[X.kind == "lot"]
    X = X.copy()
    sig = SM._utc(X.signal_time)
    X["entry_re"] = sig + pd.Timedelta(seconds=LAG_G)          # T2g
    if pricing == "VA":
        X["rp"] = X.r - CONST
        X["priced"] = "VA"
    else:  # Q1: NBBO touch at the re-timed entry and 15:55:57 flatten, VA fallback, 3% sanity guard
        risk = (X.entry - X.stop).abs()
        ek = [(s, t.floor("ms")) for s, t in zip(X.symbol, X.entry_re)]
        e = np.array([QD.get(k, (np.nan, np.nan))[1 if sd > 0 else 0] for k, sd in zip(ek, X.side)], float)
        e = np.where(np.isfinite(e) & (np.abs(e / X.entry - 1) <= 0.03), e, np.nan)
        oke = np.isfinite(e)
        r = np.where(oke, X.r - X.side * (e - X.entry) / risk, X.r - CONST)
        fl = X.exit_reason.str.contains("flatten").values
        xk = [(s, (pd.Timestamp(f"{d} 15:55", tz=NY) + pd.Timedelta(seconds=57)).tz_convert("UTC").floor("ms")) for s, d in zip(X.symbol, X.date)]
        x = np.array([QD.get(k, (np.nan, np.nan))[0 if sd > 0 else 1] for k, sd in zip(xk, X.side)], float)
        x = np.where(np.isfinite(x) & (np.abs(x / X.exit - 1) <= 0.03), x, np.nan)
        okx = fl & np.isfinite(x) & oke
        r = r + np.where(okx, X.side * (x - X.exit) / risk, 0.0)
        X["rp"] = r
        X["priced"] = np.where(oke, "nbbo", "VA")
    return pd.DataFrame({"setup": X.setup, "symbol": X.symbol, "side": X.side, "account": X.account, "date": X.date,
                         "entry_time": X.entry_re, "r": X.rp, "kind": X.kind, "exit_reason": X.exit_reason,
                         "priced": X.priced}).reset_index(drop=True)


def quote_points(P, W):
    X = pd.concat([P, W], ignore_index=True) if len(W) else P
    pts = set((s, (t + pd.Timedelta(seconds=LAG_G)).floor("ms")) for s, t in zip(X.symbol, SM._utc(X.signal_time)))
    for s, d in set(zip(X.symbol, X.date)):
        pts.add((s, (pd.Timestamp(f"{d} 15:55", tz=NY) + pd.Timedelta(seconds=57)).tz_convert("UTC").floor("ms")))
    return pts


def fetch(pts):
    sys.path.insert(0, str(FV / "r1/vendors/scripts"))
    import fetch_quotes_lib as QL
    from concurrent.futures import ThreadPoolExecutor
    QD = FP.quote_table()
    need = sorted(p for p in pts if p not in QD)
    t0 = time.time()
    with ThreadPoolExecutor(24) as ex:
        rows = list(ex.map(QL.get, need))
    N = pd.DataFrame(rows, columns=["symbol", "t", "bid", "ask", "bsz", "asz", "age_s"])
    out = HERE / "data/quotes_tm.parquet"
    if out.exists():
        N = pd.concat([pd.read_parquet(out), N], ignore_index=True)
    N.to_parquet(out)
    return {"points": len(need), "seconds": round(time.time() - t0, 1), "missing": int(N.bid.isna().sum())}


def verdicts(pred, live):
    """per setup: avg R, avg R w/o best day, shrunk C3-BAR2 estimate; agreement pred vs live."""
    def per(D):
        o = {}
        for s, g in D.groupby("setup"):
            day = g.groupby("date").r.sum()
            n = len(g); avg = g.r.mean()
            wob = (g.r.sum() - day.max()) / max(n - (g.date == day.idxmax()).sum(), 1) if len(day) > 1 else np.nan
            o[s] = {"n": n, "avg": avg, "wob": wob, "shrunk": n / (n + 150) * avg + 150 / (n + 150) * (-0.10)}
        return o
    a, b = per(live), per(pred)
    common = [s for s in a if s in b and a[s]["n"] >= 10 and b[s]["n"] >= 10]
    res = {}
    for k in ("avg", "wob", "shrunk"):
        L = np.array([a[s][k] > 0 for s in common]); Pp = np.array([b[s][k] > 0 for s in common])
        res[k] = {"n": len(common), "agree": float((L == Pp).mean()) if common else None,
                  "false_pass": int((Pp & ~L).sum()), "live_bad": int((~L).sum()), "false_fail": int((~Pp & L).sum())}
    return res


def run(runs, tag, do_fetch=False, which_list=("calibration", "holdout", "all"), eras=None):
    P = FP.lots_from_runs(Path(runs))
    # r without costs: rebuild from trade csv pnl/risk is not stored; use r + LR8 cost estimate (=0 when unknown)
    W = whatifs_etb(runs, P)
    T = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(str(Path(runs) / "tasks*.csv")))], ignore_index=True)
    T = T[T.get("enabled", True) == True] if "enabled" in T else T
    cv = T[["account", "day"]].drop_duplicates().rename(columns={"day": "date"})
    cv["date"] = cv.date.astype(str)
    out = {"runs": str(runs), "lots": len(P), "etb_whatifs": len(W), "account_sessions": len(cv),
           "sessions": sorted(cv.date.unique())}
    QD = None
    if do_fetch:
        out["fetch"] = fetch(quote_points(P, W))
    QD = FP.quote_table()
    live = SM.load_live()
    preds = {}
    for name, kw in (("VA", dict(pricing="VA")), ("Q1", dict(pricing="Q1", QD=QD)), ("VA_noE", dict(pricing="VA", E3r=False)), ("VA_E3x", dict(pricing="VA", ext=True)),
                     ("P0", None)):
        if kw is None:
            X = stack(P, W, "VA", True); X["r"] = X.r + CONST; preds[name] = X; continue
        preds[name] = stack(P, W, **kw)
    eras = eras or {"all": (None, None)}
    for name, X in preds.items():
        X.to_parquet(HERE / f"out/pred_{tag}_{name}.parquet")
        for era, (lo, hi) in eras.items():
            c = cv if lo is None else cv[(cv.date >= lo) & (cv.date <= hi)]
            for which in which_list:
                for scope in ("all", "clean"):
                    m = SM.score(X, cover=c, which=which, scope=scope, min_n=5)
                    lv = live[live.setup.isin(SM.setups_for(which))].copy()
                    lv["date"] = lv.date.astype(str)
                    lv = lv.merge(c, on=["account", "date"])
                    xx = X[X.setup.isin(SM.setups_for(which))].merge(c, on=["account", "date"])
                    m["verdicts"] = verdicts(xx, lv)
                    out[f"{name}/{era}/{which}/{scope}"] = m
    json.dump(out, open(HERE / f"out/score_{tag}.json", "w"), indent=1, default=str)
    keys = ["live_trades", "pred_trades", "match", "extra", "r_bias", "level_bias_trade_weighted", "setup_level_bias",
            "setup_pearson", "setup_spearman", "setup_sign_agree", "setup_n"]
    for k, m in out.items():
        if isinstance(m, dict) and "match" in m:
            print(k, {x: (round(m[x], 4) if isinstance(m.get(x), float) else m.get(x)) for x in keys})
    return out


if __name__ == "__main__":
    eras = json.loads(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[3].startswith("{") else None
    run(sys.argv[1], sys.argv[2], do_fetch="--fetch" in sys.argv, eras=eras)
