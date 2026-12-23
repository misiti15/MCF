"""B3 task 3 (POST HOC): is the carry-over cost / composition or the entry signal, and is any level above 0 after costs? 2-year screen.
Outcomes per trade: R net, X = R - control; GR gross R; K cost; KX cost advantage over control; GX gross excess (X = GX + KX); XE, XA excess over control
matched on entry-cost / ATR% decile; XO excess of the opposite side on the same rows; DIR = (X - XO)/2 side-specific; COMP = (X + XO)/2 side-neutral.
Educational only - not financial advice.   carry_why.py <score dir> <results dir> <scratch dir>"""
import carry as CA
from carry import *
T = Path(sys.argv[3]); q = np.load(T / "decomp.npz"); ids = q["ids"]; Z = {k: q[k][:, o] for k in ("Co", "K", "Kc", "So", "E", "CE", "CA", "n20")}
n_, s_, x_ = N[ids], S[ids], X[ids]; XO = Z["So"] - Z["Co"]
V = {"R": s_, "X": x_, "GR": s_ + Z["K"], "K": Z["K"], "KX": Z["Kc"] - Z["K"], "GX": x_ - Z["Kc"] + Z["K"], "XE": s_ - Z["CE"], "XA": s_ - Z["CA"], "XO": XO, "DIR": (x_ - XO) / 2, "COMP": (x_ + XO) / 2}
OUTC = list(V); cell0 = cell; win = np.array([s[1]["window"] for s in specs])[ids]; adv = np.array([s[1]["min_adv"] for s in specs])[ids]; gm = geom[ids]
strata = np.array([f"{a}|{b}|{c}|{int(d/1e6)}" for a, b, c, d in zip(cell[ids], gm, win, adv)])
CA.cell = cell[ids]                                                           # decile() / cellw() now work on the ids subset
P1 = lambda r: {k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items() if k in ("v", "se", "ci", "p2", "wo_best", "h1", "h2")}


def strat_contrast(v, ok, lab, nq=4):
    """top minus bottom quarter inside each label group with >= 8 specs; groups weighted by their specs."""
    w = np.zeros(len(v)); used = 0
    for c in np.unique(lab[ok]):
        k = np.flatnonzero(ok & (lab == c) & np.isfinite(v)); m = len(k) // nq
        if len(k) < 2 * nq: continue
        z = k[np.argsort(v[k], kind="stable")]; w[z[-m:]] += len(k) / m; w[z[:m]] -= len(k) / m; used += len(k)
    return w / used, used / ok.sum()


def slope(y, ok, lab, ctl=()):
    """contrast weights of the OLS slope on y after label fixed effects and controls (slope = w @ outcome)."""
    k = np.flatnonzero(ok); dm = lambda a: a - pd.Series(a).groupby(lab[k]).transform("mean").to_numpy(); a = dm(y[k])
    if len(ctl): A = np.c_[tuple(dm(c[k]) for c in ctl)]; a = a - A @ np.linalg.lstsq(A, a, rcond=None)[0]
    w = np.zeros(len(y)); w[k] = a / (a @ a); return w


def go2(sel, out, W, lab):
    fs = day_stats(n_[:, sel], s_[:, sel]); b = day_stats(n_[:, sel], x_[:, sel]); fs["x_t"], fs["x_eq_t"], fs["x_avg"] = b.t, b.eq_t, b.avg; el, base, _ = make(fs, sel.sum()); ok = el & okout(n_[:, out])
    n, dd = n_[:, out], days[out]; vo = {k: v[:, out] for k, v in V.items()}; ns = n_[:, sel].sum(1); fm = {k: V[k][:, sel].sum(1) / np.maximum(ns, 1) for k in V}; fE = Z["E"][:, sel].sum(1) / np.maximum(ns, 1); no = n.sum(1)
    k = np.flatnonzero(ok); R = {"scored": int(ok.sum()), "contrast": {}, "deciles": {}}; Bs = {}
    for part in (OUTC[:4], OUTC[4:8], OUTC[8:]): Bs |= {o_: (Boot(k, n, dd, W, {o_: vo[o_]})) for o_ in part}
    f = lambda w, o_: Bs[o_](w, o_)
    R["n20_share"] = float(Z["n20"][k][:, out].sum() / no[k].sum()); R["mean_cost"] = f(ok / ok.sum(), "K")["v"]; R["all"] = {o_: P1(f(ok / ok.sum(), o_)) for o_ in OUTC}
    for m in ("avg", "t", "eq_t", "wo2", "eff", "x_t", "x_eq_t"):
        d = decile(fs[m].to_numpy(float), ok); t, u = cellw(d, 9, ok), cellw(d, 0, ok); R["contrast"][m] = {o_: P1(f(t - u, o_)) for o_ in OUTC}; R["deciles"][m] = {"top": {o_: P1(f(t, o_)) for o_ in OUTC}, "bottom": {o_: P1(f(u, o_)) for o_ in OUTC}}
        p = d == 9; R["deciles"][m]["top_pooled_R"] = pooled(p, n, vo["R"]); R["deciles"][m]["top_R_by_cell"] = {str(c): P1(f((p & (CA.cell == c)) / (p & (CA.cell == c)).sum(), "R")) for c in np.unique(CA.cell)}
        R["deciles"][m]["specs_R_pos"] = [int((vo["R"][p].sum(1) > 0).sum()), int(p.sum())]
        print(lab, m, "| top-bottom", {o_: (R["contrast"][m][o_]["v"], R["contrast"][m][o_]["se"]) for o_ in OUTC}, "\n      top", {o_: R["deciles"][m]["top"][o_]["v"] for o_ in OUTC}, flush=True)
    xt, xa = fs.x_t.to_numpy(float), fs.x_avg.to_numpy(float); R["composition"] = {}
    for nm, l in (("cells", CA.cell), ("cells x exit x window x floor", strata)):
        w, cov = strat_contrast(xt, ok, l); R["composition"]["quarter: " + nm] = {"cover": float(cov)} | {o_: P1(f(w, o_)) for o_ in ("R", "X", "XE", "XA", "DIR", "COMP")}
        for cn, ct in (("none", ()), ("sel cost", (fE,)), ("sel cost + cost adv", (fE, fm["KX"]))):
            w = slope(xa, ok, l, ct); R["composition"][f"slope: {nm} / {cn}"] = {o_: P1(f(w, o_)) for o_ in ("R", "X", "XE", "DIR")}
    # deciles of x_t among specs WITHOUT an atr condition; rank correlations of each component with itself later (descriptive, not a ranking config)
    has = np.array([any(c[0] == "atr_d_pct" for c in s[1]["conds"]) for s in specs])[ids]; R["atr_cond_specs"] = int((ok & has).sum()); w, cov = strat_contrast(xt, ok & ~has, CA.cell); R["composition"]["quarter: cells, no ATR% condition"] = {"cover": float(cov)} | {o_: P1(f(w, o_)) for o_ in ("R", "X", "XE", "DIR")}
    R["self_rho"] = {}; mo = {o_: vo[o_].sum(1) / np.maximum(no, 1) for o_ in OUTC}
    for o_ in OUTC:
        z1, z2 = pd.Series(fm[o_][k]).groupby(strata[k]).rank(pct=True), pd.Series(mo[o_][k]).groupby(strata[k]).rank(pct=True); R["self_rho"][o_] = [float(spearmanr(fm[o_][k], mo[o_][k])[0]), float(np.corrcoef(z1, z2)[0, 1])]
    # which part of the spread between specs in later excess is just the label
    y = mo["X"][k]; R["r2_labels_X"] = float(1 - ((y - pd.Series(y).groupby(strata[k]).transform("mean")) ** 2).sum() / ((y - y.mean()) ** 2).sum()); R["r2_adj_X"] = 1 - (1 - R["r2_labels_X"]) * (len(y) - 1) / (len(y) - len(np.unique(strata[k])))
    # which conditions fill the top decile
    d = decile(xt, ok); rows = []; cs = [{f"{c[0]}:{'hi' if c[1] in ('>=', '>') else 'lo' if c[1] in ('<=', '<') else c[2]}" for c in specs[i][1]["conds"]} for i in ids]
    for c in sorted(set().union(*cs)):
        h = np.array([c in z for z in cs]) & ok
        if h.sum() >= 150: rows.append({"dir": lab, "cond": c, "specs": int(h.sum()), "in_top": float((d[h] == 9).mean()), "in_bottom": float((d[h] == 0).mean()), "sel_X": float(xa[h].mean()), "out_X": float(mo["X"][h].mean()), "out_XE": float(mo["XE"][h].mean()), "out_DIR": float(mo["DIR"][h].mean()), "out_R": float(mo["R"][h].mean()), "cost": float(mo["K"][h].mean())})
    print(json.dumps({a: R[a] for a in ("scored", "n20_share", "mean_cost", "composition", "self_rho", "r2_labels_X", "r2_adj_X", "atr_cond_specs")}), json.dumps(R["all"])); print(json.dumps(R["deciles"]["x_t"]))
    return R, rows


if __name__ == "__main__":
    W1, W2 = day_draws(VAL.sum(), 2000), day_draws(FIT.sum(), 2000); a, r1 = go2(FIT, VAL, W1, "forward"); b, r2 = go2(VAL, FIT, W2, "reverse")
    json.dump({"note": "POST HOC, 2-year screen; Educational only - not financial advice", "forward": a, "reverse": b}, open(OUT / "carry_why.json", "w"), indent=0); pd.DataFrame(r1 + r2).round(4).to_csv(OUT / "carry_conditions.csv", index=False)
    c = pd.DataFrame(r1).sort_values("in_top"); print(c.tail(14).round(3).to_string(), "\n", c.head(8).round(3).to_string())
