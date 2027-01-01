# Educational only — not financial advice
"""KH-10 leak skeptic, step 3: the gated cells re-scored with OWN code on OWN inputs, and the leak re-reads.
Inputs: scratch skl/own_universe.parquet (step 2: nine facts, s9, y from the raw bar packs) and
skl/own_news_flags.parquet (step 1: headline facts from the raw news pull).  Nothing of the run's analyst /
holdout code is imported: own Newton logistic fit (L2, C = 1), own top-K, own matcher, own statistics.
Bar study on Live session bars with live-ingested Alpaca news stamps.  No trade, no R, no cost line.
The HOLDOUT was already scored once by the run; every row here that is not a replication is
"exploratory, post-hoc (skeptic)", counted, and cannot be a finalist.  Research only."""
import json, math, os
import numpy as np, pandas as pd

SCR = "/home/user/kh10-scratch"
RUN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(RUN, "skeptic_leak")

U = pd.read_parquet(f"{SCR}/skl/own_universe.parquet")
F = pd.read_parquet(f"{SCR}/skl/own_news_flags.parquet")
assert (U.session.values == F.session.values).all() and (U.symbol.values == F.symbol.values).all()
U["hl_any"] = (F.n_all > 0).values; U["hl_strict"] = (F.n_0930 > 0).values; U["hl_0900"] = (F.n_0900 > 0).values
U["hl_eve"] = (F.n_eve > 0).values; U["hl_res"] = (F.n_res > 0).values; U["hl_other"] = U.hl_any & ~U.hl_res
U["hl_named"] = (F.n_named > 0).values; U["hl_res_named"] = (F.n_named_res > 0).values
U["hl_batch_only"] = U.hl_any & ~U.hl_strict
U["or20_q5"] = np.minimum((U.or20_pr * 5).astype(int), 4)
U["gap_t3"] = np.minimum((U.gap_pr * 3).astype(int), 2); U["rvol_t3"] = np.minimum((U.rvol20_pr * 3).astype(int), 2)
U = U.sort_values(["session", "symbol"]).reset_index(drop=True)
DEV = U[U.block10 == "dev"].reset_index(drop=True); HOLD = U[U.block10 == "holdout"].reset_index(drop=True)
assert DEV.session.nunique() == 16 and HOLD.session.nunique() == 24


# ---------------------------------------------------------------------------------------------- tools (own)
def fit_logit(X, y, lam=1.0):
    """min sum logloss + 0.5*lam*|w|^2 (intercept free): Newton steps.  Returns (intercept, w)."""
    X = np.asarray(X, float); y = np.asarray(y, float)
    Z = np.column_stack([np.ones(len(X)), X]); b = np.zeros(Z.shape[1]); P = np.eye(Z.shape[1]) * lam; P[0, 0] = 0
    for _ in range(100):
        p = 1 / (1 + np.exp(-Z @ b))
        g = Z.T @ (p - y) + P @ b
        H = (Z * (p * (1 - p))[:, None]).T @ Z + P
        step = np.linalg.solve(H, g); b = b - step
        if np.abs(step).max() < 1e-12:
            break
    return b[0], b[1:]


def top_mask(df, score, k):
    t = pd.DataFrame({"s": df.session.values, "n": df.symbol.values, "v": -np.asarray(score, float)})
    o = t.sort_values(["s", "v", "n"], kind="mergesort")
    return (o.groupby("s").cumcount() < k).reindex(t.index).to_numpy()


def recall(df, mask, ycol="y"):
    y = df[ycol].to_numpy(float)
    return 100 * pd.Series(y * mask).groupby(df.session.values).sum() / pd.Series(y).groupby(df.session.values).sum()


def reorder(df, flag, pool, keep):
    r = pd.DataFrame({"s": df.session.values, "n": df.symbol.values, "v": -df.s9.to_numpy(float), "f": ~df[flag].to_numpy(bool)})
    base = r.sort_values(["s", "v", "n"], kind="mergesort")
    r["rk"] = base.groupby("s").cumcount().reindex(r.index)
    t = r[r.rk < pool].sort_values(["s", "f", "rk"], kind="mergesort")
    return (t.groupby("s").cumcount() < keep).reindex(r.index).fillna(False).to_numpy(bool)


def nw_t(x, L=3):
    x = np.asarray(x, float); n = len(x); e = x - x.mean(); v = e @ e / n
    for l in range(1, min(L, n - 1) + 1):
        v += 2 * (1 - l / (L + 1)) * (e[l:] @ e[:-l]) / n
    return float(x.mean() / math.sqrt(v / n)) if v > 0 else 0.0


def stats(v):
    v = pd.Series(v).dropna().sort_index(); n = len(v); s = v.sort_values(ascending=False, kind="mergesort"); tot = v.sum()
    sd = v.std(ddof=1)
    return {"sessions": n, "mean": float(v.mean()), "wo_best": float(s.iloc[1:].mean()), "wo_top2": float(s.iloc[2:].mean()),
            "best_day": str(s.index[0]), "best_share": float(s.iloc[0] / tot) if tot > 0 else None,
            "day_t": float(v.mean() / (sd / math.sqrt(n))) if sd > 0 else 0.0, "carry_t": nw_t(v.values), "pos_days": int((v > 0).sum())}


def match(df, unit, pool, k=5):
    """Own matcher: same session x or20 quintile x gap tercile x rvol20 tercile; the k nearest pool names by |s9|
    (ties A-Z).  Returns list of (unit position, [control positions in order])."""
    key = df.session.astype(str) + "|" + df.or20_q5.astype(str) + df.gap_t3.astype(str) + df.rvol_t3.astype(str)
    s9 = df.s9.to_numpy(float); sym = df.symbol.to_numpy(str); out = []
    for _, ix in pd.Series(np.arange(len(df))).groupby(key.values).indices.items():
        ev, pl = ix[unit[ix]], ix[pool[ix]]
        if not len(ev) or not len(pl):
            continue
        pl = pl[np.argsort(sym[pl], kind="stable")]
        for i in ev:
            c = pl[pl != i]
            o = np.argsort(np.abs(s9[c] - s9[i]), kind="stable")[:k]
            if len(o):
                out.append((i, c[o]))
    return out


def matched(df, unit, pool, ycol="y"):
    """Per-session unit rate, control rate (mean over units of the unit's control mean), PB1 (first control against
    the unit's other controls), in %."""
    y = df[ycol].to_numpy(float); ses = df.session.to_numpy(str)
    m = match(df, np.asarray(unit, bool), np.asarray(pool, bool))
    i = np.array([a for a, _ in m]); cm = np.array([y[c].mean() for _, c in m])
    ur = pd.Series(y[i]).groupby(ses[i]).mean() * 100; cr = pd.Series(cm).groupby(ses[i]).mean() * 100
    m2 = [(a, c) for a, c in m if len(c) >= 2]
    i2 = np.array([a for a, _ in m2])
    p1 = pd.Series([y[c[0]] for _, c in m2]).groupby(ses[i2]).mean() * 100
    p0 = pd.Series([y[c[1:]].mean() for _, c in m2]).groupby(ses[i2]).mean() * 100
    return ur, cr, p1, p0, len(m), int(np.asarray(unit, bool).sum())


ROWS, PER = [], {}


def add(cfg, label, role, block, v, n, level=None, base=None, **extra):
    r = {"cfg": cfg, "label": label, "role": role, "block": block, "n": int(n), "level": level, "base": base}
    r.update(stats(v)); r.update(extra); ROWS.append(r); PER[(cfg, block)] = pd.Series(v).sort_index()
    return r


def a1_form(cfg, label, role, flag, ratio=None, fit_df=None):
    """S = s9 + (c/b) * flag; c/b from the DEV fit of y on [s9, flag] unless `ratio` is given."""
    fd = DEV if fit_df is None else fit_df
    if ratio is None:
        _, w = fit_logit(fd[["s9", flag]].to_numpy(float), fd.y.to_numpy(float)); ratio = w[1] / w[0]
    for blk, D in (("holdout", HOLD),):
        r1 = recall(D, top_mask(D, D.s9 + ratio * D[flag].astype(float), 50)); r0 = recall(D, top_mask(D, D.s9, 50))
        hits1 = int((D.y.to_numpy(bool) & top_mask(D, D.s9 + ratio * D[flag].astype(float), 50)).sum())
        hits0 = int((D.y.to_numpy(bool) & top_mask(D, D.s9, 50)).sum())
        add(cfg, label, role, blk, r1 - r0, len(D), float(r1.mean()), float(r0.mean()), c_over_b=float(ratio), hits=hits1, hits_base=hits0,
            flag_rows=int(D[flag].sum()))
    # DEV: leave-one-session-out when the weight is fitted
    if fit_df is None and role != "sweep":
        v = {}
        for s in sorted(DEV.session.unique()):
            tr, te = DEV[DEV.session != s], DEV[DEV.session == s].reset_index(drop=True)
            _, w = fit_logit(tr[["s9", flag]].to_numpy(float), tr.y.to_numpy(float))
            v[s] = float((recall(te, top_mask(te, te.s9 + w[1] / w[0] * te[flag].astype(float), 50)) - recall(te, top_mask(te, te.s9, 50))).iloc[0])
        add(cfg, label + " (leave-one-session-out)", role, "dev", pd.Series(v), len(DEV), flag_rows=int(DEV[flag].sum()))
    return ratio


def a2_form(cfg, label, role, flag):
    for blk, D in (("dev", DEV), ("holdout", HOLD)):
        r1 = recall(D, reorder(D, flag, 100, 50)); r0 = recall(D, top_mask(D, D.s9, 50))
        add(cfg, label, role, blk, r1 - r0, len(D), float(r1.mean()), float(r0.mean()), flag_rows=int(D[flag].sum()))


def b_form(cfg, label, role, unit_fn, pool_fn):
    for blk, D in (("dev", DEV), ("holdout", HOLD)):
        ur, cr, p1, p0, nm, nu = matched(D, unit_fn(D), pool_fn(D))
        add(cfg, label, role, blk, ur - cr, nm, float(ur.mean()), float(cr.mean()), units=nu, unmatched=nu - nm,
            ratio=float(ur.mean() / cr.mean()))
        add(cfg + "/PB1", "control against control of " + cfg, "placebo of " + cfg, blk, p1 - p0, nm, float(p1.mean()), float(p0.mean()))
        add(cfg + "/net", cfg + " net of its own PB1", "derived", blk, (ur - cr) - (p1 - p0).reindex(ur.index), nm)


B = lambda c: (lambda D: D[c].to_numpy(bool))          # noqa: E731
NB = lambda c: (lambda D: ~D[c].to_numpy(bool))        # noqa: E731

# ---------------------------------------------------------------------------------------------- replications
c_b = a1_form("A1", "REPLICATION recall@50(s9 + c*hl_any) - recall@50(s9)", "replication", "hl_any")
a2_form("A2", "REPLICATION re-order: top 100 by s9, headline names first, keep 50", "replication", "hl_any")
b_form("B1", "REPLICATION matched precision, units hl_any, pool no headline", "replication", B("hl_any"), NB("hl_any"))
b_form("C1", "REPLICATION units hl_other, pool no headline at all", "replication", B("hl_other"), NB("hl_any"))
# C1 net of lane B's PB1 (the registered gate)
for blk in ("dev", "holdout"):
    add("C1/net-of-B1-PB1", "C1 net of B1's PB1 (registered gate)", "derived", blk, PER[("C1", blk)] - PER[("B1/PB1", blk)], 0)
a1_form("DA5-hl_strict", "REPLICATION s9 + hl_strict (items before 09:30)", "replication", "hl_strict")
b_form("DB5", "REPLICATION B1 form, units hl_strict, pool hl_strict = 0", "replication", B("hl_strict"), NB("hl_strict"))
b_form("DC3", "REPLICATION units hl_res, pool no headline", "replication", B("hl_res"), NB("hl_any"))

# ---------------------------------------------------------------------------------------------- leak re-reads (extra configurations)
X = "exploratory, post-hoc (skeptic)"
for f, nm in (("hl_0900", "items stamped before 09:00 (the 08:30 sweep is the last one in)"),
              ("hl_eve", "items stamped before 00:00 of the session date (prior evening / weekend only)")):
    a1_form(f"X-A1-{f}", f"A1 form, {nm}; weight refitted on DEV", X, f)
    a2_form(f"X-A2-{f}", f"A2 form, {nm}", X, f)
    b_form(f"X-B1-{f}", f"B1 form, units {nm}; pool = no such item", X, B(f), NB(f))
    b_form(f"X-C1-{f}", f"C1 form, units {nm} and no results headline; pool = no headline at all", X,
           (lambda D, f=f: D[f].to_numpy(bool) & ~D.hl_res.to_numpy(bool)), NB("hl_any"))
a2_form("X-A2-hl_strict", "A2 form, items before 09:30", X, "hl_strict")
b_form("X-C1-hl_strict", "C1 form, units items before 09:30 and no results headline; pool = no headline at all", X,
       (lambda D: D.hl_strict.to_numpy(bool) & ~D.hl_res.to_numpy(bool)), NB("hl_any"))
b_form("X-B1-batch_only", "B1 form, units whose ONLY item is the 09:30-09:35 batch; pool = no headline at all", X, B("hl_batch_only"), NB("hl_any"))
# symbol-tag errors: only items whose headline names the company
a1_form("X-A1-hl_named", "A1 form, flag = an item whose headline names the company; weight refitted on DEV", X, "hl_named")
b_form("X-B1-hl_named", "B1 form, units = an item whose headline names the company; pool = no headline at all", X, B("hl_named"), NB("hl_any"))
b_form("X-C1-hl_named", "C1 form, units = named item and no results headline; pool = no headline at all", X,
       (lambda D: D.hl_named.to_numpy(bool) & ~D.hl_res.to_numpy(bool)), NB("hl_any"))
b_form("X-DC3-named", "DC3 form, units = a results headline that names the company; pool = no headline at all", X, B("hl_res_named"), NB("hl_any"))
# Amendment 1 robustness: the weight fitted without DEV 2026-10-30 (the 39-distinct-name session)
r15 = a1_form("X-A1-dev15", "A1 with the weight fitted on 15 DEV sessions (2026-10-30 left out)", X, "hl_any", fit_df=DEV[DEV.session != "2026-10-30"])
# season imbalance: is the failure the results-season weight?  fixed ratios and the in-sample HOLDOUT fit (upper bound, NOT a result)
for q in (0.10, 0.25, 1.00):
    a1_form(f"X-A1-ratio{q:.2f}", f"A1 form with a fixed c/b = {q:.2f} (no fit)", "sweep", "hl_any", ratio=q)
r_h = a1_form("X-A1-holdoutfit", "A1 form with the weight fitted ON the HOLDOUT (in-sample upper bound, not a result)", "sweep", "hl_any", fit_df=HOLD)

T = pd.DataFrame(ROWS)
T.to_csv(os.path.join(OUT, "03_cells.csv"), index=False)
pd.DataFrame({f"{c}|{b}": v for (c, b), v in PER.items()}).to_csv(os.path.join(OUT, "03_per_session.csv"))
summ = {"note": "Educational only - not financial advice. Bar study on Live session bars with live-ingested news stamps; own code, own inputs.",
        "c_over_b_own_fit": float(c_b), "c_over_b_frozen": 0.46853936383550715, "c_over_b_dev15": float(r15), "c_over_b_holdout_in_sample": float(r_h),
        "rows": {"dev": int(len(DEV)), "holdout": int(len(HOLD))}, "movers": {"dev": int(DEV.y.sum()), "holdout": int(HOLD.y.sum())},
        "extra_configurations": sorted({r["cfg"] for r in ROWS if r["cfg"].startswith("X-") and "/" not in r["cfg"]})}
summ["n_extra_configurations"] = len(summ["extra_configurations"])
json.dump(summ, open(os.path.join(OUT, "03_summary.json"), "w"), indent=1)
pd.set_option("display.width", 260); pd.set_option("display.max_rows", 300)
print(json.dumps(summ, indent=1))
print(T[["cfg", "block", "n", "sessions", "level", "base", "mean", "wo_best", "wo_top2", "best_share", "day_t", "carry_t", "pos_days"]].round(3).to_string())
