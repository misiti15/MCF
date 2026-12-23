"""VERDICT main: steps 1-3 and 6 (step 4 ensemble.py, step 5 crosstime.py). Educational only - not financial advice."""
import json, time, sys
import numpy as np, pandas as pd
import common as C, lib
SM = C.SM
t0 = time.time()
pop = C.patch_scorer()
P = C.replay(); L = C.live_all()
L = L[SM._cover_mask(L, C.COVER)].reset_index(drop=True)
WITH_Q = "--q" in sys.argv
Vs = lib.variants(P, with_q=WITH_Q)
if WITH_Q: print("VQ missing quotes", Vs["VQ"].attrs.get("missing_quotes"), "of", len(P) + int(P.exit_reason.astype(str).str.contains("flatten").sum()))
res = {"configs": [], "note": "Educational only - not financial advice."}
cfg = lambda *a: res["configs"].append(" / ".join(map(str, a)))

# ---------- selection on CAL16
sel = {}
for v in [k for k in ("VA", "VQ") if k in Vs]:
    b, _ = lib.level_bias(Vs[v], L, pop["CAL16"], "all"); sel[v] = b; cfg("select", v, "CAL16", "all")
prim = min(sel, key=lambda v: abs(sel[v]["setup_level"]))
if "VA" in sel and abs(abs(sel[prim]["setup_level"]) - abs(sel["VA"]["setup_level"])) <= 0.005: prim = "VA"
m = 0.0
while True:
    X = Vs[prim].copy(); X["r"] = X.r - m
    b, _ = lib.level_bias(X, L, pop["CAL16"], "all"); cfg("margin", prim, m)
    if b["setup_level_ci"][1] <= 0 or m > 0.3: break
    m = round(m + 0.005, 3)
res["selection"] = {"cal_bias": sel, "primary_variant": prim, "margin": m, "cal_after_margin": b}
PV = Vs[prim].copy(); PV["r"] = PV.r - m; Vs["PRIM"] = PV
print("primary", prim, "margin", m, b, flush=True)

# ---------- step 1 + scorer rows
s1 = {}
for pname in ("CAL16", "WIDE", "OLD8", "EXT"):
    for v in ("V0", "VA", "VQ", "PRIM"):
        if v not in Vs: continue
        for sc in ("all", "clean"):
            b, j = lib.level_bias(Vs[v], L, pop[pname], sc)
            sm = SM.score(Vs[v][["setup", "symbol", "entry_time", "r", "account"]], cover=C.COVER, which=pname, scope=sc,
                          live=L, per_setup=False)
            b.update({k: sm.get(k) for k in ("match", "extra", "r_bias", "r_bias_ci", "setup_pearson", "setup_spearman",
                                              "setup_sign_agree", "setup_n", "live_trades", "pred_trades")})
            # sign agreement only where |live avg| > 1 SE (day clustered)
            pt = lib.paired_d(Vs[v], L, pop[pname], sc)
            if len(pt):
                sel1 = pt[(pt.live.abs() > pt.se)]  # se of the difference ~ >= se of live: conservative
                b["sign_agree_live_gt_1se"] = float((np.sign(sel1.pred) == np.sign(sel1.live)).mean()) if len(sel1) else None
                b["n_live_gt_1se"] = int(len(sel1))
                rng = np.random.default_rng(3); sp = []
                for _ in range(1000):
                    k = pt.iloc[rng.integers(0, len(pt), len(pt))]
                    sp.append(k.pred.rank().corr(k.live.rank()))
                b["spearman_ci"] = [float(np.nanpercentile(sp, 2.5)), float(np.nanpercentile(sp, 97.5))]
            b2 = abs(b["setup_level"]) <= 0.01 and b["setup_level_ci"][0] <= 0 and b["trade_weighted"] <= 0.01
            b["B2prime_pass"] = bool(b2)
            b["B3_pass"] = bool((b.get("setup_pearson") or 0) >= 0.9 and (b.get("setup_sign_agree") or 0) >= 0.9)
            s1[f"{pname}|{v}|{sc}"] = b; cfg("step1", pname, v, sc)
            if v == "PRIM" and sc == "all":
                j.to_csv(C.V + f"/per_setup_{pname}.csv")
res["step1"] = s1

# breakdown on WIDE (PRIM, all)
b, j = lib.level_bias(Vs["PRIM"], L, pop["WIDE"], "all")
sig = pd.concat([pd.read_parquet(C.B + "/live_signals.parquet", columns=["setup", "day", "reason"]),
                 pd.read_parquet(C.F + "/r1/pairlearn/data/journal_ctx.parquet", columns=["strategy", "day", "reason"]).rename(columns={"strategy": "setup"})])
sig = sig[(sig.day.astype(str).str[:10] >= "2026-11-17") & (sig.day.astype(str).str[:10] <= "2026-12-17")]
etb = sig.reason.fillna("").str.lower().str.contains("shortable|split-tape").groupby(sig.setup).mean()
j["fam"] = [lib.fam(s) for s in j.index]; j["side"] = ["short" if "short" in s.lower() else "long" for s in j.index]
side = P.groupby("setup").side.first(); j["side"] = np.where(side.reindex(j.index) < 0, "short", "long")
j["etb_heavy"] = etb.reindex(j.index).fillna(0) >= 0.10; j["gen"] = j.fam.eq("GEN")
bd = {}
for col in ("fam", "side", "etb_heavy", "gen"):
    g = j.groupby(col).d.agg(["count", "mean", lambda x: (x > 0).mean()])
    g.columns = ["setups", "mean_bias", "share_optimistic"]
    bd[col] = g.round(4).reset_index().astype({col: str}).to_dict("records")
res["step1_breakdown_WIDE_PRIM_all"] = bd
j.to_csv(C.V + "/per_setup_WIDE_detail.csv")

# ---------- step 2 verdicts (on setups with >=10/>=10 in cover)
s2 = {}
for pname in ("CAL16", "WIDE", "OLD8", "EXT"):
    for v in ("V0", "PRIM"):
        for sc in ("all",):
            p = lib.restrict(Vs[v], pop[pname], sc); l = lib.restrict(L, pop[pname], sc)
            sp, sl = lib.setup_stats(p), lib.setup_stats(l)
            ix = sp.index.intersection(sl.index); ix = ix[(sp.loc[ix].n >= 10) & (sl.loc[ix].n >= 10)]
            vp, vl = lib.verdicts(sp.loc[ix]), lib.verdicts(sl.loc[ix])
            s2[f"{pname}|{v}|{sc}"] = lib.confusion(vp, vl); cfg("step2", pname, v, sc)
            if pname == "WIDE" and v == "PRIM":
                out = sp.loc[ix].add_suffix("_pred").join(sl.loc[ix].add_suffix("_live")).join(vp.add_prefix("P_")).join(vl.add_prefix("L_"))
                out.round(4).to_csv(C.V + "/verdicts_WIDE.csv")
res["step2"] = s2
w = s2["WIDE|PRIM|all"]
res["B1prime_pass"] = bool(all(w[k]["agree"] >= 0.9 and (w[k]["false_pass_share_of_live_bad"] or 0) <= 0.10
                               for k in ("BAR2_shrunk", "FOOTRACE_keep", "SIGN_WO")))

# ---------- step 3 random effects
s3 = {}
for pname in ("CAL16", "WIDE", "WIDE+EXT"):
    names = pop["WIDE"] + pop["EXT"] if pname == "WIDE+EXT" else pop[pname]
    for v in ("V0", "PRIM"):
        tab = lib.paired_d(Vs[v], L, names, "all")
        s3[f"{pname}|{v}"] = lib.worth(tab); cfg("step3", pname, v)
        if v == "PRIM":
            fams = {}
            for f, g in tab.groupby("fam"):
                if len(g) >= 4: fams[f] = lib.worth(g); cfg("step3fam", pname, f)
            s3[f"{pname}|PRIM|by_family"] = fams
            if pname == "WIDE": tab.round(4).to_csv(C.V + "/paired_WIDE.csv")
res["step3"] = s3

# ---------- step 6 one-sided screen
s6 = {}
for pname in ("CAL16", "WIDE", "WIDE+EXT"):
    names = pop["WIDE"] + pop["EXT"] if pname == "WIDE+EXT" else pop[pname]
    p = lib.restrict(Vs["PRIM"], names, "all"); l = lib.restrict(L, names, "all")
    sl = lib.setup_stats(l)
    for N in (10, 15, 23):
        for thr in (-0.05, -0.10, -0.15):
            rows = []
            for s, g in p.groupby("setup"):
                ds = sorted(g.date.unique())
                if len(ds) < N or s not in sl.index or sl.loc[s].n < 10: continue
                gg = g[g.date.isin(ds[:N])]
                rows.append((s, gg.r.mean() <= thr, sl.loc[s].avg < 0, sl.loc[s].wo <= 0))
            if not rows:
                s6[f"{pname}|N{N}|{thr}"] = {"n": 0}; continue
            d = pd.DataFrame(rows, columns=["s", "flag", "loser", "loser_wo"])
            o = {"n": len(d), "flagged": int(d.flag.sum()), "live_losers": int(d.loser.sum())}
            for lc in ("loser", "loser_wo"):
                tp = int((d.flag & d[lc]).sum())
                o[f"precision_{lc}"] = tp / d.flag.sum() if d.flag.sum() else None
                o[f"recall_{lc}"] = tp / d[lc].sum() if d[lc].sum() else None
            o["flagged_live_winners"] = d[d.flag & ~d.loser].s.tolist()
            s6[f"{pname}|N{N}|{thr}"] = o; cfg("step6", pname, N, thr)
res["step6"] = s6
res["seconds"] = time.time() - t0
res["n_configs"] = len(res["configs"])
json.dump(res, open(C.V + ("/RESULTS_q.json" if WITH_Q else "/RESULTS_noq.json"), "w"), indent=1, default=str)
print("done", round(time.time() - t0, 1), "s; configs", len(res["configs"]))
