"""WALKFWD step 1: forward decision value of Session replay (frozen corrections) vs live-only, per PREREG.md.
Educational only - not financial advice. Research only. Labels: Live = run-1 journals (LR8); Session replay =
r1/livepath/replay_all_lots.parquet (calibrated as-traded, 11-17..12-17), VA = r - 0.036R frozen; VQ = NBBO touch."""
import json, math, sys
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import norm, spearmanr

W = Path(__file__).resolve().parent
F = W.parent.parent
sys.path.insert(0, str(F / "r2/verdict/scripts"))
import common as C   # noqa: E402
import lib as VL     # noqa: E402

DATES_D = ["2026-11-26", "2026-12-03", "2026-12-10"]
END = "2026-12-21"
KAPPAS = [0.25, 0.5, 1.0, 2.0]
SEFLOOR = 0.05
B = 500
res = json.load(open(F / "r2/verdict/RESULTS_q.json"))
TAU_FAM = {k: v["tau"] for k, v in res["step3"]["WIDE+EXT|PRIM|by_family"].items()}
TAU_DEF = res["step3"]["WIDE|PRIM"]["tau"]
pop = json.load(open(F / "r2/verdict/populations.json"))
HOLD = set(pop["WIDE"]) | set(pop["OLD8"])


def fam(s):
    return VL.fam(s)


def tau(s):
    return TAU_FAM.get(fam(s), TAU_DEF)


# ------------------------------------------------------------------ data -> setup x date matrices
L = C.live_all()
L = L[L.date <= END]
P0 = C.replay()
VARS = {"VA": P0.assign(r=P0.r - 0.036)}
if "--q" in sys.argv:
    VARS["VQ"] = VL.reprice(P0, 30.0)
dates = sorted(set(L.date) | set(P0.date))
di = {d: i for i, d in enumerate(dates)}
setups = sorted(set(L.setup))
si = {s: i for i, s in enumerate(setups)}
NS, ND = len(setups), len(dates)


def mats(D):
    D = D[D.setup.isin(si)]
    g = D.groupby(["setup", "date"]).r.agg(["count", "sum"]).reset_index()
    c = np.zeros((NS, ND)); s = np.zeros((NS, ND))
    c[g.setup.map(si), g.date.map(di)] = g["count"]; s[g.setup.map(si), g.date.map(di)] = g["sum"]
    return c, s


LC, LS = mats(L)
DARR = np.array(dates)


def stats(c, s, w, mask):
    """c,s: (n, ND); w: (ND,) multiplicities; mask: (n, ND) bool window. Returns dict of arrays."""
    cw = c * w * mask; sw = s * w * mask
    n = cw.sum(1); tot = sw.sum(1)
    with np.errstate(invalid="ignore", divide="ignore"):
        m = tot / n
        act = (c > 0) & mask
        G = (w * act).sum(1)
        e = np.where(act, (s - m[:, None] * c) / n[:, None], 0.0)
        se = np.sqrt((w * e ** 2).sum(1) * G / np.maximum(G - 1, 1))
        dsum = np.where(act & (w > 0), s, -np.inf)
        b = dsum.argmax(1)
        rows = np.arange(len(c))
        wb = w[b]
        wo = (tot - wb * s[rows, b]) / (n - wb * c[rows, b])
        bshare = np.where(tot > 0, wb * s[rows, b] / tot, np.nan)
        dm = np.where(act, s / np.where(c > 0, c, 1), 0.0)
        mu = (w * dm).sum(1) / G
        var = (w * act * (dm - mu[:, None]) ** 2).sum(1) / np.maximum(G - 1, 1)
        tday = mu / np.sqrt(var / G)
    return dict(n=n, tot=tot, m=m, se=se, G=G, wo=wo, bshare=bshare, tday=tday)


def build_rows():
    rows = []
    for D in DATES_D:
        pre = DARR <= D; post = (DARR > D) & (DARR <= END)
        ap = stats(LC, LS, np.ones(ND), np.broadcast_to(pre, (NS, ND)))
        apo = stats(LC, LS, np.ones(ND), np.broadcast_to(post, (NS, ND)))
        for name in [k for k in VARS]:
            pass
        PC, PS = mats(VARS["VA"])
        rp = stats(PC, PS, np.ones(ND), np.broadcast_to(pre & (DARR >= "2026-11-17"), (NS, ND)))
        ok = (ap["n"] >= 5) & (rp["n"] >= 5) & (apo["n"] >= 10) & (apo["G"] >= 3)
        for i in np.flatnonzero(ok):
            rows.append(dict(D=D, setup=setups[i], i=i, fam=fam(setups[i]), sel=setups[i].startswith("GEN") and setups[i] not in HOLD))
    return pd.DataFrame(rows)


ROWS = build_rows()


def predict(w, var="VA", m_last=None, kappa=None):
    """All predictors for every row under date weights w. Returns DataFrame-like dict of arrays aligned with ROWS."""
    PC, PS = mats(VARS[var]) if var not in _PM else _PM[var]
    _PM[var] = (PC, PS)
    out = {k: np.full(len(ROWS), np.nan) for k in
           ["ma", "sa", "mb", "sb", "mb2", "sb2", "mc1", "sc1", "mc2", "sc2", "y_wo", "y_avg", "y_keep", "y_bar2",
            "post_n", "half_odd", "half_even"]}
    for D in DATES_D:
        r = np.flatnonzero(ROWS.D.values == D)
        if not len(r):
            continue
        ii = ROWS.i.values[r]
        pre = DARR <= D; post = (DARR > D) & (DARR <= END); rep = pre & (DARR >= "2026-11-17")
        lc, ls = LC[ii], LS[ii]
        pm = np.broadcast_to(pre, lc.shape).copy()
        if m_last is not None:      # keep only the last m live ACTIVE sessions before D
            act = (lc > 0) & pm
            rk = np.cumsum(act[:, ::-1], 1)[:, ::-1]
            pm = act & (rk <= m_last)
        a = stats(lc, ls, w, pm)
        b = stats(PC[ii], PS[ii], w, np.broadcast_to(rep, lc.shape))
        b2m = np.broadcast_to(rep, lc.shape) & ~((lc > 0) & np.broadcast_to(pre, lc.shape))
        b2 = stats(PC[ii], PS[ii], w, b2m)
        y = stats(lc, ls, w, np.broadcast_to(post, lc.shape))
        full = stats(lc, ls, w, np.broadcast_to(DARR <= END, lc.shape))
        ta = np.array([tau(setups[k]) for k in ii])
        sa = np.maximum(a["se"], SEFLOOR)
        sb = np.sqrt(ta ** 2 + np.maximum(b["se"], SEFLOOR) ** 2)
        sb2 = np.sqrt(ta ** 2 + np.maximum(b2["se"], SEFLOOR) ** 2)
        def pool(m1, s1, m2, s2):
            w1 = 1 / s1 ** 2; w2 = np.where(np.isfinite(m2), 1 / s2 ** 2, 0.0)
            m2 = np.nan_to_num(m2)
            m1n = np.nan_to_num(m1); w1 = np.where(np.isfinite(m1), w1, 0.0)
            ww = w1 + w2
            return (m1n * w1 + m2 * w2) / ww, 1 / np.sqrt(ww)
        mc1, sc1 = pool(a["m"], sa, b["m"], sb)
        mc2, sc2 = pool(a["m"], sa, b2["m"], sb2)
        out["ma"][r], out["sa"][r] = a["m"], sa
        out["mb"][r], out["sb"][r] = b["m"], sb
        out["mb2"][r], out["sb2"][r] = b2["m"], sb2
        out["mc1"][r], out["sc1"][r] = mc1, sc1
        out["mc2"][r], out["sc2"][r] = mc2, sc2
        out["y_wo"][r] = y["wo"] > 0
        out["y_avg"][r] = y["m"]
        out["post_n"][r] = y["n"]
        keep = ~((full["G"] >= 15) & (full["n"] >= 30) & (full["m"] <= 0) & (full["wo"] <= 0) & (full["tday"] <= -1.5))
        out["y_keep"][r] = keep
        sh = full["n"] / (full["n"] + 150) * full["m"] + 150 / (full["n"] + 150) * (-0.10)
        out["y_bar2"][r] = sh > 0
        # split-half reliability of the post window (odd / even active sessions)
        act = (lc > 0) & np.broadcast_to(post, lc.shape)
        k = np.cumsum(act, 1)
        out["half_odd"][r] = stats(lc, ls, w, act & (k % 2 == 1))["m"]
        out["half_even"][r] = stats(lc, ls, w, act & (k % 2 == 0))["m"]
    return out


_PM = {}


def auc(score, y):
    y = np.asarray(y, bool); s = np.asarray(score, float)
    ok = np.isfinite(s); y, s = y[ok], s[ok]
    n1, n0 = y.sum(), (~y).sum()
    if n1 == 0 or n0 == 0:
        return np.nan
    rk = pd.Series(s).rank().values
    return (rk[y].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)


def metrics(o, idx, pred, kappa):
    m, s = o["m" + pred][idx], o["s" + pred][idx]
    y = o["y_wo"][idx].astype(bool)
    ok = np.isfinite(m)
    p = norm.cdf(kappa * m / s)
    p = np.where(ok, p, 0.5)
    brier = float(np.mean((p - y) ** 2))
    fp = float(((p > 0.5) & ~y).sum() / max((~y).sum(), 1))
    ya = o["y_avg"][idx]
    sp = spearmanr(np.where(ok, m, 0), ya).statistic
    return dict(brier=brier, auc=auc(np.where(ok, m, -9), y), false_pass=fp,
                spearman=float(sp), auc_keep=auc(np.where(ok, m, -9), o["y_keep"][idx].astype(bool)),
                auc_bar2=auc(np.where(ok, m, -9), o["y_bar2"][idx].astype(bool)),
                pass_rate=float((p > 0.5).mean()), n=int(len(idx)), live_good=float(y.mean()))


def main():
    w1 = np.ones(ND)
    out = {"note": "Educational only - not financial advice. Step 1 walk-forward, PREREG.md. Engine labels: (a) Live, "
                   "(b) Session replay VA (r-0.036), (c) pooled.", "rows": int(len(ROWS)),
           "rows_by_D": ROWS.D.value_counts().to_dict(), "setups": int(ROWS.setup.nunique())}
    sel = np.flatnonzero(ROWS.sel.values); scd = np.flatnonzero(~ROWS.sel.values)
    out["n_sel_rows"], out["n_scored_rows"] = int(len(sel)), int(len(scd))
    o = predict(w1)
    # selection on S_sel
    choice = {}
    grid = []
    for pr in ["a", "b", "c1", "c2"]:
        best = None
        for k in KAPPAS:
            mt = metrics(o, sel, pr, k)
            grid.append(dict(pred=pr, kappa=k, **mt))
            if best is None or mt["brier"] < best[1]:
                best = (k, mt["brier"])
        choice[pr] = best[0]
    cbest = "c1" if metrics(o, sel, "c1", choice["c1"])["brier"] <= metrics(o, sel, "c2", choice["c2"])["brier"] else "c2"
    out["selection"] = {"kappa": choice, "c_variant": cbest, "grid_sel": grid}
    # scored set, point estimates
    sc = {}
    for pr in ["a", "b", "c1", "c2"]:
        sc[pr] = metrics(o, scd, pr, choice[pr])
        sc[pr + "_by_D"] = {D: metrics(o, scd[ROWS.D.values[scd] == D], pr, choice[pr]) for D in DATES_D}
        sc[pr + "_GEN"] = metrics(o, scd[ROWS.fam.values[scd] == "GEN"], pr, choice[pr]) if (ROWS.fam.values[scd] == "GEN").any() else None
    out["scored"] = sc
    out["sel_set_scores"] = {pr: metrics(o, sel, pr, choice[pr]) for pr in ["a", "b", "c1", "c2"]}
    # noise ceiling: split-half reliability of the post window itself
    hs = np.isfinite(o["half_odd"]) & np.isfinite(o["half_even"])
    out["noise_ceiling"] = {"post_split_half_pearson": float(np.corrcoef(o["half_odd"][hs], o["half_even"][hs])[0, 1]),
                            "post_split_half_sign_agree": float((np.sign(o["half_odd"][hs]) == np.sign(o["half_even"][hs])).mean()),
                            "rows": int(hs.sum()),
                            "pre_live_vs_post_live_pearson(a)": float(np.corrcoef(o["ma"][scd], o["y_avg"][scd])[0, 1]),
                            "pre_replay_vs_post_live_pearson(b)": float(np.corrcoef(np.nan_to_num(o["mb"][scd]), o["y_avg"][scd])[0, 1])}
    # day-clustered bootstrap of the c - a differences on T1
    rng = np.random.default_rng(20261222)
    cv = cbest
    diffs = []
    for _ in range(B):
        w = np.bincount(rng.integers(0, ND, ND), minlength=ND).astype(float)
        ob = predict(w)
        ok = np.isfinite(ob["y_avg"][scd]) & np.isfinite(ob["ma"][scd])
        ix = scd[ok]
        ma = metrics(ob, ix, "a", choice["a"]); mc = metrics(ob, ix, cv, choice[cv]); mb = metrics(ob, ix, "b", choice["b"])
        diffs.append(dict(dbrier=mc["brier"] - ma["brier"], dauc=mc["auc"] - ma["auc"], dfp=mc["false_pass"] - ma["false_pass"],
                          dbrier_b=mb["brier"] - ma["brier"], dauc_b=mb["auc"] - ma["auc"]))
    dd = pd.DataFrame(diffs)
    ci = {k: [float(dd[k].quantile(0.025)), float(dd[k].median()), float(dd[k].quantile(0.975))] for k in dd}
    out["bootstrap_c_minus_a"] = ci
    pa, pc = sc["a"], sc[cv]
    out["pass_test"] = dict(c_variant=cv, brier_better=bool(pc["brier"] < pa["brier"] and ci["dbrier"][2] < 0),
                            auc_better=bool(pc["auc"] > pa["auc"] and ci["dauc"][0] > 0),
                            false_pass_ok=bool(pc["false_pass"] <= pa["false_pass"]))
    out["pass_test"]["PASS"] = all(out["pass_test"][k] for k in ("brier_better", "auc_better", "false_pass_ok"))
    # live sessions saved at equal accuracy (T1 AUC), scored set
    curve = []
    for m in [1, 2, 3, 5, 8, 12, None]:
        om = predict(w1, m_last=m)
        curve.append(dict(m=m if m else "all", auc_a=metrics(om, scd, "a", choice["a"])["auc"],
                          auc_c=metrics(om, scd, cv, choice[cv])["auc"],
                          brier_a=metrics(om, scd, "a", choice["a"])["brier"],
                          brier_c=metrics(om, scd, cv, choice[cv])["brier"]))
    cu = pd.DataFrame(curve)
    # 'all' = the mean number of live active sessions before D on the scored rows
    nall = float(np.mean([((LC[i] > 0) & (DARR <= d)).sum() for i, d in zip(ROWS.i.values[scd], ROWS.D.values[scd])]))
    out["mean_live_sessions_before_D_scored"] = nall
    xs = [1, 2, 3, 5, 8, 12, nall]
    aa = cu.auc_a.values
    saved = {}
    for m in [3, 5, 8, 12]:
        target = float(cu.loc[cu.m == m, "auc_c"].iloc[0])
        eq = None
        for j in range(6):
            lo, hi = aa[j], aa[j + 1]
            if (lo - target) * (hi - target) <= 0 and hi != lo:
                eq = xs[j] + (target - lo) / (hi - lo) * (xs[j + 1] - xs[j]); break
        saved[m] = None if eq is None else eq - m
    out["sessions_curve"] = curve
    out["live_sessions_saved_T1_auc"] = saved
    ROWS.assign(**{k: v for k, v in o.items()}).to_csv(W / "step1_rows.csv", index=False)
    json.dump(out, open(W / "step1_results.json", "w"), indent=1, default=float)
    print(json.dumps({k: v for k, v in out.items() if k not in ("selection",)}, indent=1, default=float)[:6000])
    print(json.dumps(out["selection"]["kappa"]), out["selection"]["c_variant"])


if __name__ == "__main__":
    main()
