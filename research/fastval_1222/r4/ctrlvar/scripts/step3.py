"""CTRLVAR step 3: forward test. (a) raw Live <= D vs (a*) adjusted Live <= D, predicting Live after D.
Secondary: (c) walkfwd c2 pooling with raw Session replay vs (c*) with adjusted Session replay.
Educational only - not financial advice."""
import json, os, sys
import numpy as np, pandas as pd
from scipy.stats import norm, spearmanr
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cv

FSET = sys.argv[1] if len(sys.argv) > 1 else "MP"
BOOT = int(sys.argv[2]) if len(sys.argv) > 2 else 500
LAM = {k: (np.inf if str(v) in ("inf", "Infinity") else float(v)) for k, v in json.load(open(cv.W + "/out/lambda.json")).items()}[FSET]
DATES_D = ["2026-11-26", "2026-12-03", "2026-12-10"]
KAPPAS = [0.25, 0.5, 1.0, 2.0]
SEFLOOR = 0.05
pop = json.load(open(cv.F + "/r2/verdict/populations.json"))
HOLD = set(pop["WIDE"]) | set(pop["OLD8"]); OLD8 = set(pop["OLD8"])
res = json.load(open(cv.F + "/r2/verdict/RESULTS_q.json"))
TAU_FAM = {k: v["tau"] for k, v in res["step3"]["WIDE+EXT|PRIM|by_family"].items()}
TAU_DEF = res["step3"]["WIDE|PRIM"]["tau"]

L = cv.load_live(); PT = cv.panel_tables(L); R = cv.load_replay()
DL = cv.daily(L); DR = cv.daily(R)
dates = sorted(set(DL.date)); ND = len(dates); di = {d: i for i, d in enumerate(dates)}
DARR = np.array(dates)
setups = sorted(DL.setup.unique()); si = {s: i for i, s in enumerate(setups)}


def mat(dd):
    c = np.zeros((len(setups), ND)); s = np.zeros((len(setups), ND))
    dd = dd[dd.setup.isin(si) & dd.date.isin(di)]
    c[dd.setup.map(si), dd.date.map(di)] = dd.n; s[dd.setup.map(si), dd.date.map(di)] = dd.s
    return c, s


LC, LS = mat(DL)


def stats(c, s, w, mask):
    cw = c * w * mask; sw = s * w * mask
    n = cw.sum(1); tot = sw.sum(1)
    with np.errstate(invalid="ignore", divide="ignore"):
        m = tot / n
        act = (c > 0) & mask
        G = (w * act).sum(1)
        e = np.where(act, (s - m[:, None] * c) / n[:, None], 0.0)
        se = np.sqrt((w * e ** 2).sum(1) * G / np.maximum(G - 1, 1))
        dsum = np.where(act & (w > 0), s, -np.inf)
        b = dsum.argmax(1); rows = np.arange(len(c)); wb = w[b]
        wo = (tot - wb * s[rows, b]) / (n - wb * c[rows, b])
        dm = np.where(act, s / np.where(c > 0, c, 1), 0.0)
        mu = (w * dm).sum(1) / G
        var = (w * act * (dm - mu[:, None]) ** 2).sum(1) / np.maximum(G - 1, 1)
        tday = mu / np.sqrt(var / G)
    return dict(n=n, tot=tot, m=m, se=se, G=G, wo=wo, tday=tday)


# rows
ROWS = []
for D in DATES_D:
    pre = DARR <= D; post = (DARR > D)
    a = stats(LC, LS, np.ones(ND), np.broadcast_to(pre, LC.shape))
    p = stats(LC, LS, np.ones(ND), np.broadcast_to(post, LC.shape))
    for i in np.flatnonzero((a["n"] >= 5) & (p["n"] >= 10) & (p["G"] >= 3)):
        s = setups[i]
        ROWS.append(dict(D=D, setup=s, i=i, fam=cv.fam(s), sel=cv.fam(s) == "GEN" and s not in HOLD, old8=s in OLD8))
ROWS = pd.DataFrame(ROWS)

# full-window betas for the secondary adjusted target
XF = cv.design(DL, PT, cv.END, FSET); BF = cv.Betas(DL, XF)
ZF = np.zeros(len(DL))
for s, idx in DL.groupby("setup").indices.items():
    sd, fm = DL.side.values[idx[0]], DL.fam.values[idx[0]]
    ZF[idx] = XF[idx] @ BF.bsetup(s, LAM, sd, fm)
LZ = np.zeros_like(LS); LZ[DL.setup.map(si), DL.date.map(di)] = DL.s.values - DL.n.values * ZF   # adjusted day sums

PRE = {}
for D in DATES_D:
    dl = DL[DL.date <= D].reset_index(drop=True)
    X = cv.design(dl, PT, D, FSET)
    dr = DR[(DR.date <= D)].reset_index(drop=True)
    Xr = cv.design(dr, PT, D, FSET)
    PRE[D] = (dl, X, dr, Xr)


def adj_one(dd, X, Bt, s, wday):
    idx = dd.index[dd.setup == s].values if s in Bt.ST or True else None
    if not len(idx):
        return np.nan, np.nan, np.nan, np.nan, 0
    sd, fm = dd.side.values[idx[0]], dd.fam.values[idx[0]]
    y = dd.s.values[idx] / dd.n.values[idx]; n = dd.n.values[idx].astype(float)
    mult = dd.date.iloc[idx].map(wday).values if wday is not None else np.ones(len(idx))
    if (mult > 0).sum() == 0:
        return np.nan, np.nan, np.nan, np.nan, 0
    b = Bt.bsetup(s, LAM, sd, fm)
    raw, adj, se_r, se_a = cv.adjusted(y, n, X[idx], b, mult)
    return raw, adj, se_r, se_a, idx


def predict(w):
    """w: (ND,) day multiplicities. Returns dict of arrays aligned with ROWS."""
    wday = pd.Series(w, index=dates)
    out = {k: np.full(len(ROWS), np.nan) for k in ["ma", "sa", "mA", "sA", "mc", "sc", "mC", "sC", "y_wo", "y_avg",
                                                   "y_keep", "y_bar2", "y_wo_adj", "y_avg_adj"]}
    full = stats(LC, LS, w, np.broadcast_to(np.ones(ND, bool), LC.shape))
    fulladj_keep = ~((full["G"] >= 15) & (full["n"] >= 30) & (full["m"] <= 0) & (full["wo"] <= 0) & (full["tday"] <= -1.5))
    sh = full["n"] / (full["n"] + 150) * full["m"] + 150 / (full["n"] + 150) * (-0.10)
    for D in DATES_D:
        r = np.flatnonzero(ROWS.D.values == D)
        dl, X, dr, Xr = PRE[D]
        Bt = cv.Betas(dl, X, wday); Br = cv.Betas(dr, Xr, wday)
        post = np.broadcast_to(DARR > D, LC.shape)
        y = stats(LC, LS, w, post); ya = stats(LC, LZ, w, post)
        for j in r:
            s = ROWS.setup.values[j]; i = ROWS.i.values[j]
            raw, adj, se_r, se_a, idx = adj_one(dl, X, Bt, s, wday)
            out["ma"][j], out["sa"][j] = raw, max(se_r, SEFLOOR) if np.isfinite(se_r) else SEFLOOR
            out["mA"][j], out["sA"][j] = adj, max(se_a, SEFLOOR) if np.isfinite(se_a) else SEFLOOR
            # replay c2: replay days that are not live days of the setup
            livedays = set(dl.date[dl.setup == s])
            rid = dr.index[(dr.setup == s) & ~dr.date.isin(livedays)].values
            tau = TAU_FAM.get(cv.fam(s), TAU_DEF)
            for key, use_adj in (("c", False), ("C", True)):
                mm, ss_ = out["ma" if not use_adj else "mA"][j], out["sa" if not use_adj else "sA"][j]
                if len(rid):
                    yy = dr.s.values[rid] / dr.n.values[rid]; nn = dr.n.values[rid].astype(float)
                    mult = dr.date.iloc[rid].map(wday).values
                    if (mult > 0).sum():
                        sd, fm = dr.side.values[rid[0]], dr.fam.values[rid[0]]
                        b = Br.bsetup(s, LAM, sd, fm) if use_adj else np.zeros(Xr.shape[1])
                        rr, aa, se1, se2 = cv.adjusted(yy, nn, Xr[rid], b, mult)
                        mb = aa if use_adj else rr
                        sb = np.sqrt(tau ** 2 + max(se2 if use_adj else se1, SEFLOOR) ** 2) if np.isfinite(se1) else np.sqrt(tau ** 2 + SEFLOOR ** 2)
                        w1, w2 = 1 / ss_ ** 2, 1 / sb ** 2
                        mm, ss_ = (mm * w1 + mb * w2) / (w1 + w2), 1 / np.sqrt(w1 + w2)
                out["m" + key][j], out["s" + key][j] = mm, ss_
            out["y_wo"][j] = y["wo"][i] > 0; out["y_avg"][j] = y["m"][i]
            out["y_wo_adj"][j] = ya["wo"][i] > 0; out["y_avg_adj"][j] = ya["m"][i]
            out["y_keep"][j] = fulladj_keep[i]; out["y_bar2"][j] = sh[i] > 0
    return out


def auc(score, y):
    y = np.asarray(y, bool); s = np.asarray(score, float)
    ok = np.isfinite(s); y, s = y[ok], s[ok]
    n1, n0 = y.sum(), (~y).sum()
    if n1 == 0 or n0 == 0:
        return np.nan
    rk = pd.Series(s).rank().values
    return (rk[y].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)


def metrics(o, idx, pr, kappa, tgt="y_wo"):
    m, s = o["m" + pr][idx], o["s" + pr][idx]
    y = o[tgt][idx].astype(bool); ok = np.isfinite(m)
    p = np.where(ok, norm.cdf(kappa * m / s), 0.5)
    ya = o["y_avg" if tgt == "y_wo" else "y_avg_adj"][idx]
    return dict(n=int(len(idx)), brier=float(np.mean((p - y) ** 2)), auc=auc(np.where(ok, m, -9), y),
                false_pass=float(((p > 0.5) & ~y).sum() / max((~y).sum(), 1)),
                spearman=float(spearmanr(np.where(ok, m, 0), ya).statistic),
                sign_agree=float((np.sign(np.where(ok, m, 0)) == np.sign(ya)).mean()),
                auc_keep=auc(np.where(ok, m, -9), o["y_keep"][idx].astype(bool)),
                auc_bar2=auc(np.where(ok, m, -9), o["y_bar2"][idx].astype(bool)),
                pass_rate=float((p > 0.5).mean()), live_good=float(y.mean()),
                level_vs_post=float(np.nanmean(m - ya)))


def main():
    w1 = np.ones(ND)
    o = predict(w1)
    sel = np.flatnonzero(ROWS.sel.values); scd = np.flatnonzero(~ROWS.sel.values)
    PR = ["a", "A", "c", "C"]
    kap = {pr: min(KAPPAS, key=lambda k: metrics(o, sel, pr, k)["brier"]) for pr in PR}
    out = {"note": "Educational only - not financial advice. CTRLVAR step 3 forward test. a = raw Live, A = adjusted Live "
                   "(factor set %s, lambda %s), c = Live+raw Session replay (walkfwd c2), C = Live+adjusted Session replay." % (FSET, LAM),
           "rows": int(len(ROWS)), "sel_rows": int(len(sel)), "scored_rows": int(len(scd)),
           "scored_setups": int(ROWS.setup.values[scd].size and len(set(ROWS.setup.values[scd]))), "kappa": kap,
           "selection": {pr: metrics(o, sel, pr, kap[pr]) for pr in PR},
           "scored": {pr: metrics(o, scd, pr, kap[pr]) for pr in PR},
           "scored_adjusted_target": {pr: metrics(o, scd, pr, kap[pr], "y_wo_adj") for pr in PR},
           "scored_by_D": {D: {pr: metrics(o, scd[ROWS.D.values[scd] == D], pr, kap[pr]) for pr in PR} for D in DATES_D},
           "OLD8": {pr: metrics(o, np.flatnonzero(ROWS.old8.values), pr, kap[pr]) for pr in PR},
           "GEN_scored": {pr: metrics(o, scd[ROWS.fam.values[scd] == "GEN"], pr, kap[pr]) for pr in PR}}
    # replay-covered subset for c vs a
    hasr = np.isfinite(o["mc"]) & (o["mc"] != o["ma"])
    out["scored_replay_subset"] = {pr: metrics(o, scd[hasr[scd]], pr, kap[pr]) for pr in PR}
    rng = np.random.default_rng(20261223)
    diffs = []
    for b in range(BOOT):
        w = np.bincount(rng.integers(0, ND, ND), minlength=ND).astype(float)
        ob = predict(w)
        ok = np.isfinite(ob["y_avg"][scd]) & np.isfinite(ob["ma"][scd]) & np.isfinite(ob["mA"][scd])
        ix = scd[ok]
        M = {pr: metrics(ob, ix, pr, kap[pr]) for pr in PR}
        diffs.append(dict(dauc_A=M["A"]["auc"] - M["a"]["auc"], dbrier_A=M["A"]["brier"] - M["a"]["brier"],
                          dfp_A=M["A"]["false_pass"] - M["a"]["false_pass"], dsp_A=M["A"]["spearman"] - M["a"]["spearman"],
                          dauc_C=M["C"]["auc"] - M["a"]["auc"], dbrier_C=M["C"]["brier"] - M["a"]["brier"],
                          dauc_Cc=M["C"]["auc"] - M["c"]["auc"]))
        if b % 50 == 0:
            print("boot", b, flush=True)
    dd = pd.DataFrame(diffs)
    out["bootstrap"] = {k: [float(dd[k].quantile(.025)), float(dd[k].median()), float(dd[k].quantile(.975))] for k in dd}
    sa, sA = out["scored"]["a"], out["scored"]["A"]
    out["pass_parts"] = dict(dauc_ci_excludes_0=bool(out["bootstrap"]["dauc_A"][0] > 0),
                             false_pass_no_higher=bool(sA["false_pass"] <= sa["false_pass"]))
    ROWS.assign(**o).to_csv(cv.W + f"/out/step3_rows_{FSET}.csv", index=False)
    json.dump(out, open(cv.W + f"/out/step3_results_{FSET}.json", "w"), indent=1, default=float)
    print(json.dumps({k: out[k] for k in ["rows", "sel_rows", "scored_rows", "kappa", "scored", "bootstrap", "pass_parts"]}, indent=1, default=float))


if __name__ == "__main__":
    main()
