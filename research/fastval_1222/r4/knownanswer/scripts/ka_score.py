"""KNOWNANSWER scoring: frozen post-process (T2g, E3r leave-family-out, VA), known-answer children (grammar G-KA1),
the INTENT + GATE + BOOK-AS-TAX yardstick and the old bars. Engine labels: FASTSIG-KA (runs_lfo), FASTSIG-LEAK
(runs_leak); truth = Live (journal run 1). usage: ka_score.py RUNS TAG [--days d1,d2,..]
Educational only - not financial advice."""
import glob, json, math, re, sys, time
from pathlib import Path
import numpy as np, pandas as pd

KA = Path(__file__).resolve().parents[1]
FV = KA.parents[1]
sys.path.insert(0, str(KA / "scripts"))
import fs_post as FP  # noqa: E402  (LR8 lot builder, frozen)
SM = FP.SM
from ka_root import root  # noqa: E402
NY = "America/New_York"
LAG_G, CONST = 54.92171, 0.036
RES = tuple(x.lower() for x in SM.RESOURCE)
PAR = json.loads((KA / "data/parents.json").read_text())
SEED = 20261223


# ------------------------------------------------------------------------------------------------ classification
def gclass(status, reason):
    r = str(reason or "").lower()
    if status == "submitted":
        return "pass"
    if status == "rejected" or any(k in r for k in RES):
        return "book"
    if "not shortable" in r or "etb" in r or "split-tape" in r:
        return "etb"
    if "spread" in r or "quote" in r or "crosscheck" in r or "two-sided" in r:
        return "spread"
    if "cost filter" in r:
        return "cost"
    return "other"


def bucket_min(ts):
    t = SM._utc(pd.Series(ts).astype(str)).dt.tz_convert(NY)
    f = t.dt.floor("5min")
    return f.dt.hour * 60 + f.dt.minute, f.dt.strftime("%H:%M")


# ------------------------------------------------------------------------------------------------ ETB leave-family-out
def etb_tables():
    B = pd.read_parquet(FV / "r2/polltape/data/borrow.parquet")
    snaps = sorted(B.snap.unique())
    BD = {(s, y): bool(sh == 1 and e == 1) for s, y, sh, e in zip(B.snap, B.symbol, B.shortable, B.easy_to_borrow)}
    S = pd.read_parquet(KA / "data/live_signals_window.parquet", columns=["day", "symbol", "strategy", "reason"])
    S = S[S.reason.fillna("").str.contains("not shortable/ETB", regex=False)]
    E = {}
    for d, s, st in zip(S.day.astype(str).str[:10], S.symbol, S.strategy):
        E.setdefault((d, s), set()).add(root(st))
    return snaps, BD, E


def borrow_cols(X, snaps, BD, E):
    snap = X.date.map(lambda d: max([s for s in snaps if s <= d], default=None))
    X["borrow_ok"] = [None if s is None else BD.get((s, y)) for s, y in zip(snap, X.symbol)]
    fam = X.setup.map(root)
    X["etb_lfo"] = [bool(E.get((d, s), set()) - {f}) for d, s, f in zip(X.date, X.symbol, fam)]
    return X


# ------------------------------------------------------------------------------------------------ engine output
def load_engine(runs, days=None):
    runs = Path(runs)
    T = []
    for f in glob.glob(str(runs / "*" / "20*" / "*.stats.json")):
        d = json.loads(open(f).read())
        if d.get("enabled"):
            T.append({"setup": d["setup"], "account": d["account"], "day": d["day"], "wall": d.get("wall"), "cpu": d.get("cpu"),
                      **{f"q_{k}": v for k, v in (d.get("ka_quotes") or {}).items() if k != "mode"}})
    T = pd.DataFrame(T)
    if days is not None:
        T = T[T.day.isin(days)]
    keep = set(zip(T.setup, T.account, T.day))
    P = FP.lots_from_runs(runs)
    P = P[[(s, a, d) in keep for s, a, d in zip(P.setup, P.account, P.date)]].reset_index(drop=True)
    sig, wif = [], []
    for s, a, d in keep:
        o = runs / a / d
        for k, lst in (("signals", sig), ("whatif", wif)):
            try:
                x = pd.read_csv(o / f"{s}.{k}.csv.gz")
            except (pd.errors.EmptyDataError, FileNotFoundError):
                continue
            if len(x):
                x["account"] = a
                x["date"] = d
                lst.append(x)
    S = pd.concat(sig, ignore_index=True).rename(columns={"strategy": "setup"})
    W = pd.concat(wif, ignore_index=True).rename(columns={"strategy": "setup"})
    W["why"] = W.meta.fillna("").str.extract(r"why=(.*)$")[0].fillna("")
    return T, P, S, W


def stack(P, W, snaps, BD, E):
    """FASTSIG-KA lots after T2g + E3r-LFO + VA; plus engine book-skipped what-ifs (same pricing) for the book-free score."""
    med = P.groupby(["setup", "exit_reason"]).cost_r.median().to_dict()
    allm = P.cost_r.median()
    W = W.copy()
    W["r_lr8"] = W.r_multiple - [med.get((s, e), allm) for s, e in zip(W.setup, W.exit_reason.astype(str))]
    etb_w = W[W.why.str.contains("not shortable|ETB", regex=True) & (W.side == -1)].copy()
    etb_w["kind"] = "etb_whatif"
    X = pd.concat([P.assign(kind="lot"), etb_w.assign(r=etb_w.r_lr8)], ignore_index=True)
    X = borrow_cols(X, snaps, BD, E)
    drop = (X.side == -1) & (X.borrow_ok.eq(False) | X.etb_lfo)
    X = X[~drop]
    X = X[(X.kind == "lot") | X.borrow_ok.eq(True)].copy()
    X["entry_re"] = SM._utc(X.signal_time.astype(str)) + pd.Timedelta(seconds=LAG_G)
    X["rp"] = X.r - CONST
    out = pd.DataFrame({"setup": X.setup.values, "symbol": X.symbol.values, "side": X.side.values,
                        "account": X.account.values, "date": X.date.astype(str).values, "signal_time": X.signal_time.astype(str).values,
                        "entry_time": pd.DatetimeIndex(X.entry_re).tz_convert("UTC"), "r": X.rp.values, "kind": X.kind.values})
    bw = W[[any(k in str(w).lower() for k in RES) for w in W.why]].copy()
    bw = borrow_cols(bw.assign(date=bw.date.astype(str)), snaps, BD, E)
    bw = bw[~((bw.side == -1) & (bw.borrow_ok.eq(False) | bw.etb_lfo))]
    book = pd.DataFrame({"setup": bw.setup.values, "symbol": bw.symbol.values, "side": bw.side.values, "account": bw.account.values,
                         "date": bw.date.values, "signal_time": bw.signal_time.astype(str).values, "r": (bw.r_lr8 - CONST).values})
    return out, book


def engine_signals(S, snaps, BD, E):
    S = S.copy()
    S["cls"] = [gclass(a, b) for a, b in zip(S.status, S.reason)]
    S["date"] = S.date.astype(str)
    S = borrow_cols(S, snaps, BD, E)
    sh = S.side == -1
    S.loc[sh & (S.cls == "pass") & (S.borrow_ok.eq(False) | S.etb_lfo), "cls"] = "etb"
    S.loc[sh & (S.cls == "etb") & S.borrow_ok.eq(True) & ~S.etb_lfo & S.reason.fillna("").str.contains("not shortable", regex=False), "cls"] = "pass"
    S["tod"], S["bucket"] = bucket_min(S.ts)
    return S[["setup", "account", "date", "symbol", "side", "tod", "bucket", "cls"]]


# ------------------------------------------------------------------------------------------------ features + gates
FEAT = pd.read_parquet(KA / "data/feat_symday.parquet").set_index(["day", "symbol"])
SPY = pd.read_parquet(KA / "data/feat_spy.parquet").set_index(["day", "bucket"]).spy_ret.to_dict()


def add_feat(D, tcol):
    D = D.copy()
    if "tod" not in D:
        D["tod"], D["bucket"] = bucket_min(D[tcol])
    k = pd.MultiIndex.from_arrays([D.date.astype(str), D.symbol.astype(str)])
    f = FEAT.reindex(k)
    for c in ("prev_close", "adv", "atr_pct", "gap", "etf"):
        D[c] = f[c].values
    D["spy"] = [SPY.get((d, b), np.nan) for d, b in zip(D.date.astype(str), D.bucket)]
    return D


GATES = {
    "T<11": ("T", lambda D: D.tod < 660), "T<13": ("T", lambda D: D.tod < 780),
    "T>=11": ("T", lambda D: D.tod >= 660), "T>=13": ("T", lambda D: D.tod >= 780),
    "P>=20": ("P", lambda D: D.prev_close >= 20), "P>=50": ("P", lambda D: D.prev_close >= 50),
    "P<=100": ("P", lambda D: D.prev_close <= 100),
    "A>=50M": ("A", lambda D: D.adv >= 5e7), "A>=200M": ("A", lambda D: D.adv >= 2e8),
    "V>=3": ("V", lambda D: D.atr_pct >= 3), "V<=3": ("V", lambda D: D.atr_pct <= 3),
    "G|>=1": ("G", lambda D: D.gap.abs() >= 1), "Gdn": ("G", lambda D: D.gap <= 0), "Gup": ("G", lambda D: D.gap >= 0),
    "Mdn": ("M", lambda D: D.spy <= 0), "Mup": ("M", lambda D: D.spy >= 0),
    "Cstk": ("C", lambda D: D.etf.eq(False)), "Cetf": ("C", lambda D: D.etf.eq(True)),
}


def child_specs(parents):
    rng = np.random.default_rng(SEED)
    names = list(GATES)
    out = []
    for p in sorted(parents):
        for g in names:
            out.append((p, (g,)))
        pairs = [(a, b) for i, a in enumerate(names) for b in names[i + 1:] if GATES[a][0] != GATES[b][0]]
        for j in rng.choice(len(pairs), size=6, replace=False):
            out.append((p, pairs[j]))
    return out


def gate_mask(D, gates):
    m = np.ones(len(D), bool)
    for g in gates:
        m &= GATES[g][1](D).fillna(False).to_numpy(dtype=bool)
    return m


# ------------------------------------------------------------------------------------------------ live side
def live_side(keep):
    L = pd.read_parquet(KA / "data/live_lots_window.parquet")
    L = L[[(s, a, d) in keep for s, a, d in zip(L.setup, L.account, L.date)]].reset_index(drop=True)
    S = pd.read_parquet(KA / "data/live_signals_window.parquet").rename(columns={"strategy": "setup", "day": "date"})
    S["date"] = S.date.astype(str).str[:10]
    S = S[[(s, a, d) in keep for s, a, d in zip(S.setup, S.account, S.date)]].copy()
    S["cls"] = [gclass(a, b) for a, b in zip(S.status, S.reason)]
    S["tod"], S["bucket"] = bucket_min(S.ts)
    return L, S[["setup", "account", "date", "symbol", "side", "tod", "bucket", "cls"]]


# ------------------------------------------------------------------------------------------------ book tax (live)
def book_tax(exclude_fams, B=500):
    L = pd.read_parquet(KA / "data/live_lots_window.parquet")
    W = pd.read_parquet(KA / "data/live_whatif_window.parquet")
    L = L[L.date <= "2026-12-17"]
    W = W[W.date <= "2026-12-17"]
    medc = L.groupby(["side", "exit_reason"]).cost_r.median().to_dict(); allc = L.cost_r.median()
    W = W[[any(k in str(w).lower() for k in RES) for w in W.why]].copy()
    W["r"] = W.r_multiple - [medc.get((s, e), allc) for s, e in zip(W.side, W.exit_reason)]
    L = L[~L.family.isin(exclude_fams)]
    W = W[~W.setup.map(root).isin(exclude_fams)]
    k = ["setup", "account", "date", "side"]
    a = L.groupby(k).r.agg(["count", "sum"]).rename(columns={"count": "nk", "sum": "rk"})
    b = W.groupby(k).r.agg(["count", "sum"]).rename(columns={"count": "nb", "sum": "rb"})
    D = a.join(b, how="outer").fillna(0).reset_index()
    D = D[D.nk > 0]
    D["n"] = D.nk + D.nb
    D["era"] = np.where(D.date < "2026-12-02", "pre", "arena")
    D["inten"] = pd.cut(D.n, [0, 3, 10, 1e9], labels=["lo", "mid", "hi"]).astype(str)
    rng = np.random.default_rng(SEED)
    out = {}
    for variant, keys in (("cell3", ["era", "side", "inten"]), ("cell2", ["era", "side"])):
        tab = {}
        for c, g in D.groupby(keys):
            c = c if isinstance(c, tuple) else (c,)
            days = g.date.unique()

            def est(h):
                return h.rk.sum() / h.nk.sum() - (h.rk.sum() + h.rb.sum()) / h.n.sum(), h.nb.sum() / h.n.sum()
            t0, d0 = est(g)
            bs = []
            gd = {d: x for d, x in g.groupby("date")}
            for _ in range(B):
                pick = rng.choice(days, size=len(days), replace=True)
                bs.append(est(pd.concat([gd[d] for d in pick]))[0])
            bs = np.array(bs)
            tab["|".join(map(str, c))] = {"tax": float(t0), "drop": float(d0), "n_setup_days": int(len(g)), "lots": int(g.nk.sum()),
                                          "book": int(g.nb.sum()), "q": [float(x) for x in np.quantile(bs, [0.025, 0.1, 0.9, 0.975])]}
        out[variant] = {"keys": keys, "cells": tab}
    return out


def tax_score(P, Bk, tax, variant):
    """Predicted live avg R per setup = engine book-free avg R + intent-weighted tax of its cells; intervals."""
    keys = tax[variant]["keys"]; cells = tax[variant]["cells"]
    X = pd.concat([P[["setup", "account", "date", "side", "r"]], Bk[["setup", "account", "date", "side", "r"]]], ignore_index=True)
    n = X.groupby(["setup", "account", "date", "side"]).r.count().rename("n").reset_index()
    n["era"] = np.where(n.date < "2026-12-02", "pre", "arena")
    n["inten"] = pd.cut(n.n, [0, 3, 10, 1e9], labels=["lo", "mid", "hi"]).astype(str)
    n["cell"] = n[keys].astype(str).agg("|".join, axis=1)
    rows = []
    for s, g in n.groupby("setup"):
        w = g.n / g.n.sum()
        tv = np.array([cells.get(c, {"tax": 0.0}).get("tax") for c in g.cell])
        q = np.array([cells.get(c, {"q": [0, 0, 0, 0]})["q"] for c in g.cell])
        x = X[X.setup == s]
        bf = x.r.mean()
        dm = x.groupby("date").r.sum(); G = len(dm)
        se = math.sqrt(((dm - x.r.mean() * x.groupby("date").r.count()) ** 2).sum() * G / max(G - 1, 1)) / len(x) if G > 1 else np.nan
        t = float((w * tv).sum()); ql = (w.values[:, None] * q).sum(0)
        h80 = math.sqrt(se ** 2 * 1.2816 ** 2 + ((ql[2] - ql[1]) / 2) ** 2); h95 = math.sqrt(se ** 2 * 1.96 ** 2 + ((ql[3] - ql[0]) / 2) ** 2)
        rows.append({"setup": s, "bf_avg": bf, "bf_n": len(x), "tax": t, "pred": bf + t, "lo80": bf + t - h80, "hi80": bf + t + h80,
                     "lo95": bf + t - h95, "hi95": bf + t + h95})
    return pd.DataFrame(rows)


# ------------------------------------------------------------------------------------------------ metrics
def sig_identity(Se, Sl):
    k = ["setup", "account", "date", "symbol", "bucket"]
    pri = {"pass": 0, "etb": 1, "spread": 2, "cost": 3, "other": 4, "book": 5}
    def first(S):
        S = S.assign(p=S.cls.map(pri)).sort_values("p")
        return S.drop_duplicates(k)
    e, l = first(Se), first(Sl)
    m = l.merge(e, on=k, how="outer", suffixes=("_l", "_e"), indicator=True)
    nl = int((m._merge != "right_only").sum()); both = m[m._merge == "both"]
    ne = int((m._merge == "right_only").sum())
    nb = both[(both.cls_l != "book") & (both.cls_e != "book")]
    return {"live_keys": nl, "matched": int(len(both)), "match": len(both) / nl if nl else np.nan, "extra": ne / nl if nl else np.nan,
            "gate_n": int(len(nb)), "gate_identity": float((nb.cls_l == nb.cls_e).mean()) if len(nb) else np.nan,
            "gate_confusion": nb.groupby(["cls_l", "cls_e"]).size().rename("n").reset_index().to_dict("records") if len(nb) else []}, m


def per_setup_verdicts(D):
    o = {}
    for s, g in D.groupby("setup"):
        day = g.groupby("date").r.sum(); n = len(g); avg = g.r.mean()
        bd = day.idxmax() if len(day) else None
        wob = (g.r.sum() - day.max()) / max(n - (g.date == bd).sum(), 1) if len(day) > 1 else np.nan
        dm = g.groupby("date").r.mean()
        t = dm.mean() / (dm.std(ddof=1) / math.sqrt(len(dm))) if len(dm) > 2 and dm.std(ddof=1) > 0 else np.nan
        o[s] = {"n": n, "avg": avg, "wob": wob, "days": int(len(day)), "t": t,
                "shrunk": n / (n + 150) * avg + 150 / (n + 150) * (-0.10),
                "fexit": bool(len(day) >= 15 and n >= 30 and avg <= 0 and (wob <= 0) and (t <= -1.5))}
    return o


def verdict_agree(pred, live, names, min_n=10):
    a, b = per_setup_verdicts(live), per_setup_verdicts(pred)
    common = [s for s in names if s in a and s in b and a[s]["n"] >= min_n and b[s]["n"] >= min_n]
    res = {}
    for k in ("avg", "wob", "shrunk"):
        L = np.array([a[s][k] > 0 for s in common]); Pp = np.array([b[s][k] > 0 for s in common])
        res[k] = {"n": len(common), "agree": float((L == Pp).mean()) if common else None, "false_pass": int((Pp & ~L).sum()),
                  "live_bad": int((~L).sum()), "false_fail": int((~Pp & L).sum()), "live_good": int(L.sum())}
    L = np.array([a[s]["fexit"] for s in common]); Pp = np.array([b[s]["fexit"] for s in common])
    res["footrace_exit"] = {"n": len(common), "agree": float((L == Pp).mean()) if common else None, "live_exits": int(L.sum()),
                            "missed_exits(false_keep)": int((L & ~Pp).sum()), "false_exits": int((Pp & ~L).sum())}
    return res


def score_named(pred, live, names, min_n=10):
    old = SM.setups_for
    SM.setups_for = lambda which="holdout": list(names)
    try:
        m = SM.score(pred, cover=None, which="x", scope="all", live=live.assign(entry_utc=SM._utc(live.entry_time.astype(str))),
                     min_n=min_n)
    finally:
        SM.setups_for = old
    return m


def cluster_ci(ps, parent_of, col="d", B=1000):
    rng = np.random.default_rng(SEED)
    ps = ps.assign(parent=ps.setup.map(parent_of))
    groups = [g[col].to_numpy() for _, g in ps.groupby("parent")]
    if not groups:
        return [np.nan, np.nan]
    bs = []
    for _ in range(B):
        idx = rng.integers(0, len(groups), len(groups))
        v = np.concatenate([groups[i] for i in idx])
        bs.append(v.mean())
    return [float(np.quantile(bs, 0.025)), float(np.quantile(bs, 0.975))]
