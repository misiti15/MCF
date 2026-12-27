"""B17 skeptic 3 (POST HOC): is there any group, known at entry, whose price part (wide stop minus 0.25 ATR, exit H, bp before costs) is clearly beyond 2 bp in MAIN and repeats in RECENT?
python sk3_groups.py old|new, then `join`. env B16_DATA. Educational only - not financial advice. One-off 5-minute simulator (E4, B17)."""
import os, sys
from pathlib import Path
import numpy as np, pandas as pd
import score as S
RES = Path(__file__).resolve().parents[1] / "results"
def load(rg):
    lo, hi = dict(old=("2021-04-01", "2024-09-30"), new=("2025-05-28", "2026-12-23"))[rg]; days = np.load(S.D / f"days_{rg}.npy", allow_pickle=True); keep = np.flatnonzero((days >= lo) & (days <= hi))
    c = ["src", "fam", "t", "k", "side", "style", "gH25", "gH50", "gH100", "hH25", "hH50", "hH100", "cent", "atrbp", "kH25", "gT25", "gT50", "gT100"]
    e = pd.read_parquet(S.D / f"trades_{rg}.parquet", columns=c, filters=[("t", ">=", int(keep[0])), ("t", "<=", int(keep[-1]))]); e = e[e[[x for x in c if x[0] in "gh"]].notna().all(axis=1)].drop(columns=["gT25", "gT50", "gT100"]).reset_index(drop=True); e["d"] = e.t.astype(int) - keep[0]; return e, len(keep)
def groups(e):
    """name -> integer code array (-1 = not in it) and labels. All known at entry; edges fixed in round numbers"""
    hr = np.digitize(e.k, [11, 17, 29, 41, 53]); hl = ["09:45-10:25", "10:30-10:55", "11:00-11:55", "12:00-12:55", "13:00-13:55", "14:00+"]; a = np.digitize(e.atrbp, [200, 300, 400, 600]); al = ["range <2%", "range 2-3%", "range 3-4%", "range 4-6%", "range 6%+"]; p = np.digitize(100 / e.cent, [20, 50, 100, 200]); pl = ["$5-20", "$20-50", "$50-100", "$100-200", "$200+"]
    st = np.where(e.src == 0, np.where(e["style"] > 0, 0, 1), np.where(e.src == 2, 2, 3)); sl = ["event follow", "event fade", "random", "pool"]; sd = (e.side > 0).to_numpy(int); dl = ["short", "long"]; out = {}
    base = st * 2 + sd; bl = [f"{x}, {y}" for x in sl for y in dl]
    for nm, g, l in (("hour", hr, hl), ("range", a, al), ("price", p, pl)): out[nm] = (base * len(l) + g, [f"{x} | {y}" for x in bl for y in l])
    out["hour x range"] = (base * 30 + hr * 5 + a, [f"{x} | {y} | {z}" for x in bl for y in hl for z in al]); out["range x price"] = (base * 25 + a * 5 + p, [f"{x} | {y} | {z}" for x in bl for y in al for z in pl]); ev = e.src == 0
    f = np.where(ev, e.fam.to_numpy(int) * 2 + (e["style"] > 0), -1); fl = {v: f"{S.EV.get(v // 20, v // 20)} {'up' if v // 2 % 10 else 'down'}, {'follow' if v % 2 else 'fade'}" for v in np.unique(f[f >= 0])}; m = max(fl) + 1; lab = [fl.get(v, "") for v in range(m)]
    out["event x range"] = (np.where(f >= 0, f * 5 + a, -1), [f"{x} | {y}" for x in lab for y in al]); out["event x hour"] = (np.where(f >= 0, f * 6 + hr, -1), [f"{x} | {y}" for x in lab for y in hl]); return out
def run(rg):
    e, T = load(rg); W = S.draws(T, 31); d = e.d.to_numpy(); C = S.costs.__wrapped__ if hasattr(S.costs, "__wrapped__") else None; R = []; L = []; pv = {(v, s): (e[f"{v}H{s}"] - e[f"{v}H25"]).to_numpy(float) for v in "gh" for s in ("50", "100")}
    for nm, (g, lab) in groups(e).items():
        m = g >= 0; G = len(lab); ix = g[m] * T + d[m]; n = np.bincount(ix, minlength=G * T).reshape(G, T).astype(float); ok = np.flatnonzero((n.sum(1) >= 300) & ((n > 0).sum(1) >= (150 if rg == "old" else 75))); n = n[ok]
        for s in ("50", "100"):
            z = np.bincount(ix, pv["g", s][m], minlength=G * T).reshape(G, T)[ok]; h = np.bincount(ix, pv["h", s][m], minlength=G * T).reshape(G, T)[ok]; mu, u = S.infl(z, n); t, b, se = S.stud(mu, u, W); L.append(np.abs(b).max(0)); hm, hu = S.infl(h, n); ht = S.stud(hm, hu, W)[0]; bst = z.max(1); ib = z.argmax(1); r = np.arange(len(ok))
            R.append(pd.DataFrame(dict(dim=nm, group=[lab[i] for i in ok], stop=S.TAG[s], n=n.sum(1).astype(int), days=(n > 0).sum(1), price_bp=mu, se=se, t=t, price_nospy=hm, nospy_t=ht, wo_best=(z.sum(1) - bst) / (n.sum(1) - n[r, ib]), best_share=np.where(z.sum(1) > 0, bst / z.sum(1), np.nan))))
    o = pd.concat(R, ignore_index=True); o["crit"] = np.quantile(np.max(L, 0), .95); o.to_parquet(OUT / f"groups_{rg}.parquet"); print(rg, "looks", len(o), "crit", o.crit[0], "beyond 0 on line:", int((o.t.abs() > o.crit).sum()))
OUT = Path(os.environ["SK3"])
if __name__ == "__main__":
    if sys.argv[1] != "join": run(sys.argv[1]); sys.exit()
    a, b = (pd.read_parquet(OUT / f"groups_{r}.parquet") for r in ("old", "new")); j = a.merge(b, on=["dim", "group", "stop"], how="left", suffixes=("", "_new")); j["lo"] = j.price_bp - j.crit * j.se; j["hi"] = j.price_bp + j.crit * j.se; pd.set_option("display.width", 260, "display.max_columns", 40, "display.max_colwidth", 60)
    j["beyond2"] = (j.lo > 2) | (j.hi < -2); print("looks MAIN", len(j), "RECENT", len(b), "| whole luck-corrected range beyond 2 bp:", int(j.beyond2.sum()), "| point beyond 2 bp:", int((j.price_bp.abs() > 2).sum()), "| MAIN |t|>2:", int((j.t.abs() > 2).sum()))
    k = j[j.price_bp_new.notna()]; q = k[~k.group.str.startswith("pool")]
    for s in (.5, 1.):
        w = q[q.stop == s]; print("stop", s, "groups", len(w), "rank corr MAIN vs RECENT raw", round(w.price_bp.corr(w.price_bp_new, method="spearman"), 3), "no SPY", round(w.price_nospy.corr(w.price_nospy_new, method="spearman"), 3)); lead = w[(w.price_bp > 2) & (w.t > 2)]; print("  MAIN >2bp and t>2:", len(lead), "RECENT mean", round(lead.price_bp_new.mean(), 2), "RECENT >2bp & t>2", int(((lead.price_bp_new > 2) & (lead.t_new > 2)).sum()), " noSPY both >2bp", int(((lead.price_nospy > 2) & (lead.price_nospy_new > 2)).sum()))
        neg = w[(w.price_bp < -2) & (w.t < -2)]; print("  MAIN <-2bp and t<-2:", len(neg), "RECENT mean", round(neg.price_bp_new.mean(), 2), "RECENT < -2 & t<-2", int(((neg.price_bp_new < -2) & (neg.t_new < -2)).sum()))
    c = ["dim", "group", "stop", "n", "days", "price_bp", "t", "price_nospy", "nospy_t", "wo_best", "best_share", "n_new", "price_bp_new", "t_new", "price_nospy_new"]; top = pd.concat([j.nlargest(12, "t"), j.nsmallest(12, "t")]); print(top[c].round(2).to_string()); one = j[j.dim.isin(["hour", "range", "price"])]; one[c + ["lo", "hi", "crit"]].to_csv(RES / "sk3_groups_oneway.csv", index=False, float_format="%.3f"); top[c + ["lo", "hi", "crit"]].to_csv(RES / "sk3_groups_extremes.csv", index=False, float_format="%.3f")
    print(one[~one.group.str.startswith("pool")].groupby(["dim", "stop"]).price_bp.agg(["min", "max", "count"]).round(2))
