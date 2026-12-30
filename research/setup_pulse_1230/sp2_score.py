"""SETUP PULSE 2 scoring (PREREG.md). Usage: sp2_score.py <extract dir> <code worktree> <out dir>.
Source: 2-year history (generator quick-screen engine). Educational only - not financial advice. Research only."""
import glob, json, re, sys
from pathlib import Path
import numpy as np, pandas as pd

X, CODE, OUT = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
LOCK = (20241101, 20250228)
BLOCKS = {"CHOOSE": (20241001, 20251231), "SCORE": (20260101, 20261012), "LIVE-ERA(history)": (20261013, 20261231)}
VARS = [("PF-1000", "pf", "all", 1000), ("PF-1030", "pf", "all", 1030), ("PF-1100", "pf", "all", 1100),
        ("NEAR-1030", "near", "all", 1030), ("STOCK-1030", "st", "all", 1030), ("GY-1030", "pf", "gy", 1030)]

meta = pd.read_csv(X / "setups_meta.csv")
gy_txt = (CODE / "config/account_graveyard.yaml").read_text()
meta["gy"] = [i in gy_txt for i in meta["id"]]
d = pd.concat(pd.read_parquet(f) for f in sorted(glob.glob(str(X / "20*.parquet"))))
d = d.merge(meta[["k", "side", "gy", "id"]], on="k")
assert not d["date"].between(*LOCK).any()

# SPY
ht = pd.read_parquet(CODE / "research/bdi/cwt/test_b/data/headtail.parquet", filters=[("symbol", "==", "SPY")])
ht["date"] = pd.to_datetime(ht["date"]).dt.strftime("%Y%m%d").astype(int)
ht = ht[~ht["date"].between(*LOCK)]
c950 = ht[ht.tod == 950].set_index("date")["c"]; c1555 = ht[ht.tod == 1555].set_index("date")["c"]
ctx = pd.concat(pd.read_parquet(f, columns=["date", "tod", "spy_fo"]) for f in glob.glob(str(CODE / "research/history2y/data/context/*.parquet")))
ctx["date"] = pd.to_datetime(ctx["date"]).dt.strftime("%Y%m%d").astype(int)
fo = ctx.pivot_table(index="date", columns="tod", values="spy_fo")
spy = pd.DataFrame(index=sorted(d["date"].unique()))
for T in (1000, 1030, 1100):
    pT = c950 * (1 + fo[T] / 100) / (1 + fo[950] / 100)
    spy[f"ret{T}"] = (c1555 / pT - 1) * 1e4
    spy[f"mom{T}"] = ((1 + fo[T] / 100) / (1 + fo[950] / 100) - 1) * 1e4


def tstat(x):
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    return float(x.mean() / x.std(ddof=1) * np.sqrt(len(x))) if len(x) > 2 and x.std(ddof=1) > 0 else float("nan")


def conc(x):
    x = np.asarray(x, float); tot = x.sum(); s = np.sort(x)[::-1]
    return (float(s[0] / tot) if tot > 0 else None, float(tot - s[:2].sum()))


def ols_t(y, cols):
    Xm = np.column_stack([np.ones(len(y))] + cols); ok = np.isfinite(Xm).all(1) & np.isfinite(y)
    Xm, y = Xm[ok], y[ok]; b = np.linalg.lstsq(Xm, y, rcond=None)[0]; e = y - Xm @ b
    se = np.sqrt(np.diag(np.linalg.inv(Xm.T @ Xm)) * (e @ e) / (len(y) - Xm.shape[1]))
    return (b / se)[1:].tolist()


def stats(call, ret):
    sb = call * ret
    bd, wo2 = conc(sb)
    return dict(n=int(len(sb)), down_share=float((call < 0).mean()), hit=float((np.sign(ret) == call).mean()),
                bp=float(sb.mean()), t=tstat(sb), best_day_share=bd, total_bp=float(sb.sum()), total_wo_top2=wo2)


def onesided(down, lb):
    v = np.where(down, -lb, 0.0); bd, wo2 = conc(v)
    return dict(total=float(v.sum()), per_day=float(v.mean()), t=tstat(v), best_day_share=bd, wo_top2=wo2,
                n_down=int(down.sum()), lb_down_avg=float(lb[down].mean()) if down.any() else None,
                lb_up_avg=float(lb[~down].mean()) if (~down).any() else None)


res, days_out, book_ps = {}, {}, {}
for name, kind, who, T in VARS:
    x = d[d["T"] == T]
    xs = x[x["gy"]] if who == "gy" else x
    if kind == "st":
        xs = xs[xs["st_nf"] >= 0]; rate = xs["st_nf"] / xs["elig"]
    else:
        rate = (xs["near"] + (xs["fired"] if kind == "pf" else 0)) / xs["elig"]
    P = xs.assign(rate=rate).groupby(["date", "side"])["rate"].mean().unstack()
    df = pd.DataFrame({"D": P["short"] - P["long"], "Ps": P["short"], "Pl": P["long"]}).sort_index()
    tr = df["D"].shift(1).rolling(20, min_periods=20)
    df["call"] = np.where(df["D"] > tr.median(), -1, 1); df.loc[tr.median().isna(), "call"] = 0
    df["z"] = (df["D"] - tr.mean()) / tr.std()
    bk = x.groupby(["date", "side"])["book_r"].sum().unstack()
    df["LB"], df["SB"] = bk["long"], bk["short"]
    df["ret"], df["mom"] = spy[f"ret{T}"], spy[f"mom{T}"]
    df["ret1030"], df["mom1030"] = spy["ret1030"], spy["mom1030"]
    df = df[(df["call"] != 0) & df["ret"].notna() & df["ret1030"].notna()]
    days_out[name] = df
    res[name] = {}
    for b, (a, z) in BLOCKS.items():
        q = df[(df.index >= a) & (df.index <= z)]
        if len(q) < 5:
            continue
        call, ret = q["call"].to_numpy(), q["ret"].to_numpy()
        momc = np.where(q["mom"] >= 0, 1, -1); sdc = np.where(q["mom1030"] >= 0, 1, -1)
        r = dict(pulse=stats(call, ret), always_long=stats(np.ones(len(q)), ret), mom_T=stats(momc, ret),
                 spydir_1030=stats(sdc, q["ret1030"].to_numpy()))
        r["corr_D_mom"] = float(np.corrcoef(q["z"], q["mom"])[0, 1])
        r["ols_ret_on_z_mom_t"] = ols_t(ret, [q["z"].to_numpy(), q["mom"].to_numpy()])
        r["ols_LB_on_down_mom_t"] = ols_t(q["LB"].to_numpy(), [(call < 0).astype(float), q["mom"].to_numpy()])
        r["one_sided"] = onesided(call < 0, q["LB"].to_numpy())
        r["one_sided_mom"] = onesided(momc < 0, q["LB"].to_numpy())
        r["LB_all_avg"] = float(q["LB"].mean()); r["LB_day_t"] = tstat(q["LB"])
        r["SB_down_avg"] = float(q.loc[q.call < 0, "SB"].mean()); r["SB_up_avg"] = float(q.loc[q.call > 0, "SB"].mean())
        # per long setup on DOWN-call days (remedies rule)
        dn = set(q.index[q.call < 0]); xl = x[(x.side == "long") & x["date"].isin(dn)].groupby("id")["book_r"].sum()
        xl = xl[x[(x.side == "long") & x["date"].isin(q.index)].groupby("id")["book_n"].sum().reindex(xl.index) > 0]
        r["per_setup"] = dict(helped=int((xl < 0).sum()), hurt=int((xl > 0).sum()), helped_R=float(-xl[xl < 0].sum()),
                              hurt_R=float(xl[xl > 0].sum()), median_R=float(-xl.median()))
        book_ps[(name, b)] = xl
        res[name][b] = r

pick = max(res, key=lambda n: (res[n]["CHOOSE"]["pulse"]["bp"], -[v[0] for v in VARS].index(n)))
OUT.mkdir(exist_ok=True)
json.dump({"pick": pick, "n_setups": dict(meta.side.value_counts()), "n_gy": dict(meta[meta.gy].side.value_counts()),
           "variants": res}, open(OUT / "results.json", "w"), indent=1, default=float)
rows = []
for n in res:
    for b, r in res[n].items():
        p, o = r["pulse"], r["one_sided"]
        rows.append(dict(variant=n, block=b, n=p["n"], down=round(p["down_share"], 2), hit=round(p["hit"], 3), bp=round(p["bp"], 1),
                         t=round(p["t"], 2), best=None if p["best_day_share"] is None else round(p["best_day_share"], 2),
                         wo2=round(p["total_wo_top2"]), AL_hit=round(r["always_long"]["hit"], 3), AL_bp=round(r["always_long"]["bp"], 1),
                         SD_hit=round(r["spydir_1030"]["hit"], 3), SD_bp=round(r["spydir_1030"]["bp"], 1), SD_t=round(r["spydir_1030"]["t"], 2),
                         MOM_hit=round(r["mom_T"]["hit"], 3), MOM_bp=round(r["mom_T"]["bp"], 1),
                         corr=round(r["corr_D_mom"], 2), z_t=round(r["ols_ret_on_z_mom_t"][0], 2),
                         os_tot=round(o["total"]), os_t=round(o["t"], 2), os_best=None if o["best_day_share"] is None else round(o["best_day_share"], 2),
                         os_wo2=round(o["wo_top2"]), osMOM_tot=round(r["one_sided_mom"]["total"]), osMOM_t=round(r["one_sided_mom"]["t"], 2),
                         LBdn=round(o["lb_down_avg"], 1), LBup=round(o["lb_up_avg"], 1), LBdn_t=round(r["ols_LB_on_down_mom_t"][0], 2),
                         SBdn=round(r["SB_down_avg"], 1), SBup=round(r["SB_up_avg"], 1),
                         helped=r["per_setup"]["helped"], hurt=r["per_setup"]["hurt"]))
v = pd.DataFrame(rows); v.to_csv(OUT / "variants.csv", index=False)
days_out[pick].round(4).to_csv(OUT / "days_pick.csv")
pd.DataFrame({b: book_ps[(pick, b)] for b in res[pick]}).round(2).to_csv(OUT / "per_setup_pick.csv")
print("PICK", pick); print(v.to_string(index=False))
