"""Score the 66 pre-registered LATE-DAY Move Hunt configs (PREREG.md). Source: 2-year screen data (E2 frames + headtail tail
bars), EOD-s1/s2 tail exits with gates cost constants (built in build_late.py). Locked block never read.
Writes results.json, grid.csv, trades_<finalist>.csv.gz. Educational only - not financial advice."""
import json, math, sys
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent
PACK = Path("/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/mh/pack")
LK = ("2024-11-01", "2025-02-28")
COLS = ["date", "symbol", "tod", "fo_atr", "dhod", "dlod", "lod_age", "ret30_atr", "vwd_atr", "rel_sec", "gap", "ret_5d",
        "up_h90", "dn_h90", "r_long_eods1", "r_long_eods2", "r_short_eods1", "r_short_eods2", "shortable_etb", "tradable"]
_B, _D = [], []
for p in sorted((H / "data").glob("late_*.parquet")):
    x = pd.read_parquet(p, columns=COLS)
    x["date"] = x.date.astype(str)
    assert not x.date.between(*LK).any()
    _B.append(x.groupby(["date", "symbol"]).agg(bl=("up_h90", "max"), bs=("dn_h90", "max")).reset_index())
    x = x[x.tradable.fillna(False).astype(bool)].copy()
    x["shortable_etb"] = x.shortable_etb.fillna(False).astype(bool)
    _D.append(x); del x
D = pd.concat(_D, ignore_index=True); del _D
D["split"] = np.where(D.date < "2025-09-01", "FIT", np.where(D.date <= "2026-10-31", "VALIDATE", "LIVE_OOS"))
# --- late move catalogue: best late move per symbol-day-side, rank per session among liquid names
best = pd.concat(_B, ignore_index=True); del _B
best["rk_l"] = best.groupby("date").bl.rank(ascending=False, method="first")
best["rk_s"] = best.groupby("date").bs.rank(ascending=False, method="first")
nper = best.groupby("date").size().rename("nliq")
# whole-day 25th h90 move (pack big_moves, decisions 09:50-14:35, capped 15:00)
bm = pd.read_csv(PACK / "big_moves.csv.gz", usecols=["date", "horizon", "side", "rank", "move_atr"])
thr = bm[(bm.horizon == "h90") & (bm["rank"] == 25)].pivot(index="date", columns="side", values="move_atr")
D = D.merge(best, on=["date", "symbol"], how="left")
D["thr_l"] = D.date.map(thr["long"]); D["thr_s"] = D.date.map(thr["short"])
print("rows", len(D), "sessions", D.date.nunique(), flush=True)
# descriptive: late top-25 share of full-day top-25
late25 = best[(best.rk_l <= 25)].merge(thr["long"].rename("t").reset_index(), on="date")
late25s = best[(best.rk_s <= 25)].merge(thr["short"].rename("t").reset_index(), on="date")
desc = {"late_top25_long_median_atr": float(late25.bl.median()), "late_top25_short_median_atr": float(late25s.bs.median()),
        "late_top25_long_share_ge_day25th": float((late25.bl >= late25.t).mean()),
        "late_top25_short_share_ge_day25th": float((late25s.bs >= late25s.t).mean()),
        "liquid_names_per_session": float(nper.mean())}
print(desc, flush=True)

def stats(x):
    if not len(x):
        return dict(n=0)
    d = x.groupby("date").r.agg(["sum", "mean"]); tot = x.r.sum(); b = d["sum"].idxmax(); top2 = d["sum"].nlargest(2).index
    t = d["mean"].mean() / (d["mean"].std(ddof=1) / np.sqrt(len(d))) if len(d) > 2 else np.nan
    return dict(n=int(len(x)), sessions=int(len(d)), avg_r=round(float(x.r.mean()), 4),
                wo_best=round(float(x[x.date != b].r.mean()), 4) if len(d) > 1 else None,
                best_share=round(float(d["sum"].max() / tot), 3) if tot > 0 else None,
                wo_top2=round(float(x[~x.date.isin(top2)].r.mean()), 4) if len(d) > 2 else None,
                day_t=round(float(t), 2) if np.isfinite(t) else None, tot_per_session=round(float(tot / len(d)), 3))

def cfgs():
    C = []
    for A in (1.0, 1.5):
        for G in (30, 60):
            for L in (0.25, 0.5):
                for ex in ("eods1", "eods2"):
                    C.append(dict(setup="LD1", id=f"LD1-A{A}-G{G}-L{L}-{ex}", side="long", win=(1400, 1530), ex=ex,
                                  q=f"tradable and fo_atr <= -{A} and lod_age >= {G} and dlod >= {L} and ret30_atr > 0"))
    for s in ("long", "short"):
        for A in (1.0, 1.5):
            for V in (0.0, 0.5):
                for w in ((1400, 1455), (1500, 1530)):
                    q = (f"tradable and fo_atr >= {A} and dhod <= 0.15 and vwd_atr >= {V} and rel_sec >= 1.0" if s == "long" else
                         f"tradable and fo_atr <= -{A} and dlod <= 0.15 and vwd_atr <= -{V} and rel_sec <= -1.0")
                    C.append(dict(setup="LD2", id=f"LD2-{s}-A{A}-V{V}-w{w[0]}-eods1", side=s, win=w, ex="eods1", q=q))
    for cn, cq in (("gap2", "gap <= -2"), ("r5d8", "ret_5d <= -8")):
        for V in (0.0, -0.25):
            for M in (0.25, 0.5):
                for ex in ("eods1", "eods2"):
                    C.append(dict(setup="LD3", id=f"LD3-{cn}-V{V}-M{M}-{ex}", side="long", win=(1400, 1530), ex=ex,
                                  q=f"tradable and {cq} and vwd_atr >= {V} and ret30_atr >= {M}"))
    for s in ("long", "short"):
        for A in (1.5, 2.0):
            for w in ((1520, 1530), (1500, 1530)):
                for ex in ("eods1", "eods2"):
                    q = (f"tradable and fo_atr >= {A} and dhod <= 0.10" if s == "long" else f"tradable and fo_atr <= -{A} and dlod <= 0.10")
                    C.append(dict(setup="LD4", id=f"LD4-{s}-A{A}-w{w[0]}-{ex}", side=s, win=w, ex=ex, q=q))
    return C

rng = np.random.default_rng(20261210)
D["k"] = D.groupby(["date", "symbol"], sort=False).ngroup().to_numpy()
SPL = D.split.to_numpy(); TOD = D.tod.to_numpy(); SH = D.shortable_etb.to_numpy()
def run(c, keep=False):
    s = c["side"]; rc = f"r_{s}_{c['ex']}"
    wm = (TOD >= c["win"][0]) & (TOD <= c["win"][1]) & np.isfinite(D[rc].to_numpy())
    if s == "short":
        wm &= SH
    m = wm & D.eval(c["q"]).fillna(False).to_numpy()
    F = D.loc[m].sort_values(["date", "symbol", "tod"]).drop_duplicates(["date", "symbol"])
    T = F.assign(r=F[rc])
    cm = wm & np.isin(D.k.to_numpy(), F.k.to_numpy())
    ci = np.flatnonzero(cm); u = rng.random(len(ci))
    cc = pd.DataFrame({"k": D.k.to_numpy()[ci], "u": u, "i": ci}).sort_values("u").drop_duplicates("k")
    Rn = D.iloc[np.sort(cc.i.to_numpy())][["date", "split", rc]].rename(columns={rc: "r"})
    mv = "up_h90" if s == "long" else "dn_h90"; bcol = "bl" if s == "long" else "bs"; rk = "rk_l" if s == "long" else "rk_s"
    th = "thr_l" if s == "long" else "thr_s"
    out = dict(cfg=c["id"], setup=c["setup"], side=s, window=list(c["win"]), exit=c["ex"], expr=c["q"])
    for sp in ("FIT", "VALIDATE", "LIVE_OOS"):
        x = T[T.split == sp]; y = Rn[Rn.split == sp]
        out[sp] = stats(x); out[sp + "_random"] = stats(y)
        if len(x):
            out[sp]["prec_late25"] = round(float((x[rk] <= 25).mean()), 4)
            out[sp]["prec_late25_from_fire"] = round(float(((x[rk] <= 25) & (x[mv] >= 0.5 * x[bcol])).mean()), 4)
            out[sp]["prec_daytop25"] = round(float((x[mv] >= x[th]).mean()), 4)
            nl = best[best.date.isin(x.date.unique())]
            tot25 = int((nl[rk] <= 25).sum())
            cap = int(((x[rk] <= 25) & (x[mv] >= 0.5 * x[bcol])).sum())
            out[sp]["capture_late25"] = round(cap / max(tot25, 1), 4)
            out[sp]["capture_late25_all_sessions"] = round(cap / max(int((best[best.date.isin(D[D.split == sp].date.unique())][rk] <= 25).sum()), 1), 4)
            out[sp]["base_rate"] = round(float(25 / nper[nper.index.isin(x.date.unique())].mean()), 4)
    T1 = T.assign(t1=np.where(T.date < "2025-10-01", "T1fit", np.where(T.date <= "2026-11-04", "T1check", "post")))
    out["T1fit"] = stats(T1[T1.t1 == "T1fit"]); out["T1check"] = stats(T1[T1.t1 == "T1check"])
    out["T1combined"] = stats(T1[T1.t1 != "post"])
    if keep:
        T[["date", "symbol", "tod", "split", "r", mv, rk]].to_csv(H / f"trades_{c['id']}.csv.gz", index=False)
    return out

if __name__ == "__main__":
    C = cfgs(); res = []
    for c in C:
        r = run(c); res.append(r)
        f, v = r["FIT"], r["VALIDATE"]
        print(f"{r['cfg']:42s} FIT n{f.get('n')} {f.get('avg_r')} t{f.get('day_t')} prec{f.get('prec_late25')} | VAL n{v.get('n')} {v.get('avg_r')} t{v.get('day_t')}", flush=True)
    # LD2 extra: EOD-s2 on FIT-best long and short (FIT n >= 100)
    for s in ("long", "short"):
        cand = [r for r in res if r["setup"] == "LD2" and r["side"] == s and r["FIT"].get("n", 0) >= 100]
        if cand:
            b = max(cand, key=lambda r: r["FIT"]["avg_r"]); c = [x for x in C if x["id"] == b["cfg"]][0]
            c2 = dict(c, ex="eods2", id=c["id"].replace("eods1", "eods2")); r = run(c2); res.append(r); C.append(c2)
            print(r["cfg"], r["FIT"].get("avg_r"), r["VALIDATE"].get("avg_r"), flush=True)
    fin = {}
    for st in ("LD1", "LD2", "LD3", "LD4"):
        cand = [r for r in res if r["setup"] == st and r["FIT"].get("n", 0) >= 100]
        if cand:
            b = max(cand, key=lambda r: r["FIT"]["avg_r"]); fin[st] = b["cfg"]
            run([x for x in C if x["id"] == b["cfg"]][0], keep=True)
    json.dump(dict(desc=desc, n_configs=len(res), finalists=fin, results=res), open(H / "results.json", "w"), indent=1, default=str)
    rows = [dict(cfg=r["cfg"], **{f"{sp}_{k}": r[sp].get(k) for sp in ("FIT", "VALIDATE", "LIVE_OOS") for k in ("n", "avg_r", "wo_best", "best_share", "day_t", "prec_late25", "capture_late25")},
                 **{f"{sp}_rand": r[sp + "_random"].get("avg_r") for sp in ("FIT", "VALIDATE")}) for r in res]
    pd.DataFrame(rows).to_csv(H / "grid.csv", index=False)
    print("finalists", fin)
