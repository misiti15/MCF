"""ANCHOR final scoring: every arm, H, STRICT regime, date split, H+m, shadow step 3. Hold-out scored once.
Educational only - not financial advice. Research only."""
import json, time, math
import numpy as np, pandas as pd
import arms as M
C, lib = M.C, M.lib
SM = C.SM
t0 = time.time()
pop = C.patch_scorer()
lots, live, SC, SD = M.load()
sel = json.load(open(M.A_DIR + "/select_cal16.json"))
ch = sel["chosen"]
kA = int(ch["A"].split("|k")[1].split("|")[0]); wA = float(ch["A"].split("|w")[1])
aB = float(ch["B"].split("alpha")[1]); cC = ch["C"].endswith("True")
configs = list(sel["configs"])
cfg = lambda s: configs.append(s)

# ---------------------------------------------------------------- predictions
timing = {}
t = time.time(); D = M.lofo(lots, SC, SD, cfgA=(kA, wA), cfgB=aB, cfgC=cC); timing["lofo_all_families_s"] = time.time() - t
cfg("FINAL lofo A/B/C/H chosen")
D["raw"] = SC.rep_avg; D["VA"] = SC.rep_avg - 0.036
DS = M.lofo(lots, SC, SD, cfgA=(kA, wA), cfgB=aB, cfgC=cC, regime="strict"); cfg("FINAL strict A/B/C/H")
IV = {"A": M.native_A(SC, D)}
for a in ("A", "B", "C", "H"):
    IV[a + "_conf"] = M.intervals(SC, D, a)
IV["A"] = IV["A"]; IVS = {a: M.intervals(SC, DS, a) for a in ("A", "B", "C", "H")}
# raw / VA intervals for reference (same conformal machinery)
for a in ("raw", "VA"):
    IV[a + "_conf"] = M.intervals(SC, D, a)

# margin H+m (diagnostic): fitted on CAL16 setup-level upper CI
cal = SC.index[(SC["pop"] == "CAL16") & SC.scorable].tolist()
def boot_ci(x, w=None, B=2000, seed=7):
    rng = np.random.default_rng(seed); x = np.asarray(x, float)
    w = np.ones(len(x)) if w is None else np.asarray(w, float)
    bs = []
    for _ in range(B):
        i = rng.integers(0, len(x), len(x)); bs.append((x[i] * w[i]).sum() / w[i].sum())
    return [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]
m = 0.0
while boot_ci((D.H - SC.live_avg)[cal])[1] > 0 and m < 0.3:
    m = round(m + 0.005, 3); D["Hm"] = D.H - m
    if boot_ci((D.Hm - SC.live_avg)[cal])[1] <= 0: break
D["Hm"] = D.H - m; cfg(f"H+m diagnostic m={m}")
IV["Hm_conf"] = M.intervals(SC, D, "Hm")

# ---------------------------------------------------------------- populations
scor = SC.index[SC.scorable]
POPS = {"CAL16": [s for s in pop["CAL16"] if s in scor], "WIDE": [s for s in pop["WIDE"] if s in scor],
        "OLD8": [s for s in pop["OLD8"] if s in scor], "EXT": [s for s in pop["EXT"] if s in scor]}
POPS["GEN"] = [s for s in POPS["WIDE"] + POPS["EXT"] if SC.loc[s, "fam"] == "GEN"]
sp = SM.split(); sp["GEN"] = POPS["GEN"]; SM.split = lambda: sp

def live_se(names):
    out = {}
    for s, g in live[live.setup.isin(names)].groupby("setup"):
        dd = g.groupby("date").r.agg(["count", "sum"]); N = len(g); G = len(dd); mu = g.r.mean()
        e = (dd["sum"] - mu * dd["count"]) / N
        out[s] = math.sqrt((e ** 2).sum() * G / max(G - 1, 1))
    return pd.Series(out)
LSE = live_se(list(scor))

def shifted(pred_col, names, src=D):
    corr = (src.loc[names, pred_col] - SC.loc[names, "rep_avg"])
    X = lots[lots.setup.isin(names)].copy(); X["r"] = X.r + X.setup.map(corr)
    return X

def metrics(col, names, src=D, iv=None, scope="all"):
    names = [s for s in names if pd.notna(src.loc[s, col])]
    if scope == "clean":
        bad = SM.bound_setup_days()
        X = shifted(col, names, src); X = X[[(a, b) not in bad for a, b in zip(X.setup, X.date)]]
        Lv = live[live.setup.isin(names)]; Lv = Lv[[(a, b) not in bad for a, b in zip(Lv.setup, Lv.date)]]
        pp = X.groupby("setup").r.agg(["count", "mean"]); ll = Lv.groupby("setup").r.agg(["count", "mean"])
        j = pp.join(ll, lsuffix="_p", rsuffix="_l", how="inner"); j = j[(j.count_p >= 10) & (j.count_l >= 10)]
        pred, lv, nl = j.mean_p, j.mean_l, j.count_l
    else:
        pred = src.loc[names, col].astype(float); lv = SC.loc[names, "live_avg"]; nl = SC.loc[names, "n_live"]
    d = pred - lv; n = len(d)
    o = dict(setups=n, setup_level=float(d.mean()), setup_level_ci=boot_ci(d.values),
             trade_weighted=float((d * nl).sum() / nl.sum()), trade_weighted_ci=boot_ci(d.values, nl.values),
             share_optimistic=float((d > 0).mean()), mae=float(d.abs().mean()))
    if n >= 3:
        o["pearson"] = float(np.corrcoef(pred, lv)[0, 1]); o["spearman"] = float(pred.rank().corr(lv.rank()))
    o["sign_agree"] = float((np.sign(pred) == np.sign(lv)).mean())
    z = lv.abs() < 0.15; o["sign_agree_near0"] = float((np.sign(pred[z]) == np.sign(lv[z])).mean()) if z.any() else None
    o["n_near0"] = int(z.sum())
    se = LSE.reindex(lv.index); g = lv.abs() > se
    o["sign_agree_gt1se"] = float((np.sign(pred[g]) == np.sign(lv[g])).mean()) if g.any() else None
    if scope == "all":
        pt = lib.paired_d(shifted(col, names, src), live, names, "all")
        if len(pt) > 1:
            t2, mu, _ = lib.dl_tau2(pt.d.values, pt.se.values); o["resid_tau"] = math.sqrt(t2)
        if iv is not None:
            I = iv.loc[names]
            o["cover80"] = float(((lv >= I.lo80) & (lv <= I.hi80)).mean()); o["cover95"] = float(((lv >= I.lo95) & (lv <= I.hi95)).mean())
            o["mean_halfwidth95"] = float(((I.hi95 - I.lo95) / 2).mean())
    o["pass_bias"] = bool(abs(o["setup_level"]) <= 0.01 and o["setup_level_ci"][1] <= 0)
    o["pass_cover"] = bool(o.get("cover95", 0) >= 0.90)
    o["pass_sign"] = bool(o["sign_agree"] >= 0.90)
    o["B3"] = bool(o.get("pearson", 0) >= 0.9 and o["sign_agree"] >= 0.9)
    return o

ARMS = ["raw", "VA", "A", "B", "C", "H", "Hm"]
ivmap = {"raw": IV["raw_conf"], "VA": IV["VA_conf"], "A": IV["A"], "B": IV["B_conf"], "C": IV["C_conf"],
         "H": IV["H_conf"], "Hm": IV["Hm_conf"]}
R = {"note": "Educational only - not financial advice. Research only.", "chosen": ch, "margin_Hm": m}
step2 = {}
for p, names in POPS.items():
    for a in ARMS:
        step2[f"{p}|{a}|all"] = metrics(a, names, D, ivmap[a]); cfg(f"score {p} {a} all")
    if p == "WIDE":
        for a in ARMS:
            step2[f"{p}|{a}|clean"] = metrics(a, names, D, None, "clean"); cfg(f"score {p} {a} clean")
    step2[f"{p}|A_conformal|all"] = metrics("A", names, D, IV["A_conf"])
    for a in ("A", "B", "C", "H"):
        step2[f"{p}|STRICT_{a}|all"] = metrics(a, names, DS, IVS[a]); cfg(f"score {p} STRICT {a}")
R["step2"] = step2
R["PASS_all_populations"] = {a: all(step2[f"{p}|{a}|all"]["pass_bias"] and step2[f"{p}|{a}|all"]["pass_cover"] and step2[f"{p}|{a}|all"]["pass_sign"]
                                    for p in ("WIDE", "OLD8", "EXT", "GEN")) for a in ARMS}

# ---------------------------------------------------------------- verdicts
VER = {}
for p in ("WIDE", "EXT", "GEN", "OLD8"):
    names = POPS[p]
    vl = lib.verdicts(lib.setup_stats(live[live.setup.isin(names)]))
    for a in ("raw", "VA", "H", "Hm", "A", "B", "C"):
        nm = [s for s in names if pd.notna(D.loc[s, a])]
        vp = lib.verdicts(lib.setup_stats(shifted(a, nm)))
        ix = vp.index.intersection(vl.index)
        VER[f"{p}|{a}"] = lib.confusion(vp.loc[ix], vl.loc[ix]); cfg(f"verdict {p} {a}")
R["verdicts"] = VER

# ---------------------------------------------------------------- session worth per family
W = {}
for a in ("VA", "H", "Hm"):
    names = POPS["WIDE"] + POPS["EXT"]
    pt = lib.paired_d(shifted(a, names), live, names, "all")
    W[f"WIDE+EXT|{a}"] = lib.worth(pt)
    W[f"WIDE|{a}"] = lib.worth(pt[pt.setup.isin(POPS["WIDE"])])
    for f, g in pt.groupby("fam"):
        if len(g) >= 4: W[f"fam:{f}|{a}"] = lib.worth(g)
    cfg(f"worth {a}")
R["worth"] = W

# ---------------------------------------------------------------- B1 (trade identity, unchanged) via the shared scorer
B1 = {}
for p in ("WIDE", "OLD8", "GEN"):
    X = shifted("H", POPS[p]); X["entry_time"] = X.entry_utc
    s = SM.score(X[["setup", "symbol", "entry_time", "r", "account"]], cover=C.COVER, which=p, scope="all", live=live.assign(entry_time=live.entry_utc), per_setup=False)
    B1[p] = {k: s.get(k) for k in ("match", "extra", "r_bias", "r_bias_ci", "setup_pearson", "setup_sign_agree", "bars")}
R["B1_scorer_H"] = B1

# ---------------------------------------------------------------- date split for C (and raw / VA on the same late window)
DSPLIT = {}
cut = "2026-12-02"
late_live = live[live.date > cut]; late_rep = lots[lots.date > cut]
rows = {}
for f, g in SC.groupby("fam"):
    train = [s for s in scor if SC.loc[s, "fam"] != f]
    mdl = M.fit_C(lots, SC, train, use_clf=cC, date_max=cut)
    for s, v in M.predict_C(mdl, lots, g.index.tolist(), date_min=cut).items(): rows[s] = v["pred"]
cfg("C date split <=12-02 -> after")
ll = late_live.groupby("setup").r.agg(["count", "mean"]); rr = late_rep.groupby("setup").r.agg(["count", "mean"])
j = ll.join(rr, lsuffix="_l", rsuffix="_r", how="inner"); j = j[(j.count_l >= 10) & (j.count_r >= 10)]
j["C"] = pd.Series(rows)
for p in ("WIDE", "EXT", "GEN", "CAL16"):
    jj = j[j.index.isin(POPS[p])].dropna()
    for a, col in (("raw", jj.mean_r), ("VA", jj.mean_r - 0.036), ("C_datesplit", jj.C)):
        d = col - jj.mean_l
        DSPLIT[f"{p}|{a}"] = dict(setups=len(jj), setup_level=float(d.mean()), ci=boot_ci(d.values) if len(d) > 1 else None,
                                  pearson=float(np.corrcoef(col, jj.mean_l)[0, 1]) if len(jj) > 2 else None,
                                  sign=float((np.sign(col) == np.sign(jj.mean_l)).mean()))
R["date_split"] = DSPLIT

# ---------------------------------------------------------------- step 3 shadow
Sh = pd.read_parquet(M.A_DIR + "/data/shadow_lots.parquet").merge(C.COVER, on=["account", "date"])
sh = Sh.groupby("setup").r.agg(["count", "mean"])
SC["n_sh"] = sh["count"].reindex(SC.index).fillna(0); SC["sh_avg"] = sh["mean"].reindex(SC.index)
both = SC[SC.scorable & (SC.n_sh >= 10)]
g_cal = float((both.loc[both.index.isin(cal), "sh_avg"] - both.loc[both.index.isin(cal), "live_avg"]).mean())
est = both.sh_avg - g_cal
S3 = {"g_cal16": g_cal, "n_both": len(both)}
d = est - both.live_avg
S3["chain_all_both"] = dict(setup_level=float(d.mean()), ci=boot_ci(d.values), pearson=float(np.corrcoef(est, both.live_avg)[0, 1]),
                            sign=float((np.sign(est) == np.sign(both.live_avg)).mean()), mae=float(d.abs().mean()))
for p in ("WIDE", "EXT", "GEN"):
    b = both[both.index.isin(POPS[p])]; e = b.sh_avg - g_cal
    S3[f"chain_{p}"] = dict(n=len(b), setup_level=float((e - b.live_avg).mean()), pearson=float(np.corrcoef(e, b.live_avg)[0, 1]),
                            sign=float((np.sign(e) == np.sign(b.live_avg)).mean()))
    for a in ("raw", "VA", "A", "B", "C", "H"):
        pr = D.loc[b.index, a]
        S3[f"{p}|{a}|vs_shadow_est"] = dict(bias=float((pr - e).mean()), pearson=float(np.corrcoef(pr, e)[0, 1]),
                                           sign=float((np.sign(pr) == np.sign(e)).mean()))
        S3[f"{p}|{a}|vs_live"] = dict(bias=float((pr - b.live_avg).mean()), pearson=float(np.corrcoef(pr, b.live_avg)[0, 1]),
                                     sign=float((np.sign(pr) == np.sign(b.live_avg)).mean()))
    cfg(f"step3 chain {p}")
low = SC[(~SC.scorable) & (SC.n_rep >= 5) & (SC.n_sh >= 5)]
e = low.sh_avg - g_cal
S3["LOWREP_n"] = len(low)
for a in ("raw", "VA", "A", "B", "C", "H"):
    pr = D.loc[low.index, a]
    S3[f"LOWREP|{a}"] = dict(bias=float((pr - e).mean()), ci=boot_ci((pr - e).values), pearson=float(np.corrcoef(pr, e)[0, 1]),
                             sign=float((np.sign(pr) == np.sign(e)).mean()))
cfg("step3 LOWREP")
R["step3_shadow_based_estimate"] = S3

# ---------------------------------------------------------------- speed (arm cost for one new setup)
t = time.time()
train = list(scor)
mdl = M.fit_C(lots, SC, train, use_clf=cC); t_fit = time.time() - t
tg = SC.index[0]
t = time.time()
for _ in range(20):
    M.arm_A(SC, SD, [tg], train, kA, wA); M.arm_B(SC, [tg], train, aB); M.predict_C(mdl, lots, [tg])
t_one = (time.time() - t) / 20
R["speed"] = dict(nightly_fit_C_s=t_fit, per_setup_all_arms_s=t_one, lofo_all_families_s=timing["lofo_all_families_s"],
                  fastsig_s_per_setup_session="5-20 (r2/fastsig measured; CWT09 115)",
                  minutes_per_setup_60_sessions=dict(low=(5 * 60 + t_one) / 60, typical=(9 * 60 + t_one) / 60, high=(20.5 * 60 + t_one) / 60))
R["configs"] = configs; R["n_configs"] = len(configs); R["seconds"] = time.time() - t0
D.to_csv(M.A_DIR + "/pred_lofo.csv"); DS.to_csv(M.A_DIR + "/pred_strict.csv")
pd.concat({k: v for k, v in IV.items()}, axis=1).to_csv(M.A_DIR + "/intervals_lofo.csv")
SC.to_csv(M.A_DIR + "/setups_scored.csv")
json.dump(R, open(M.A_DIR + "/results.json", "w"), indent=1, default=str)
print("done", round(R["seconds"], 1))
