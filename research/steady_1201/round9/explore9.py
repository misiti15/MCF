"""ROUND 9 FIT exploration (in sample only): full grid of in-play selection x indicator family x window x hold.
  python explore9.py -> out/explore_fit.csv, out/fit_diag.json. Educational only - not financial advice."""
import itertools, json, math, time
import numpy as np, pandas as pd
import r9lib as L
import book9 as B

R = B.prep(pd.read_parquet(L.DATA / "rows_FIT.parquet"))
days = sorted(R.date.unique())
FAMS = [("mom6", 4), ("mom6", 5), ("mom6", 6), ("fade6", 4), ("fade6", 5), ("fade6", 6), ("mom8", 6), ("mom8", 8),
        ("fade8", 6), ("fade8", 8), ("gapgo", 0.0), ("gapgo", 1.0), ("gapfade", None), ("pullback", 0.0),
        ("pullback", 1.0), ("vwaprev", 2.0), ("vwaprev", 3.0)]
WINS = [(15, 60), (15, 330), (60, 240)]
KS = (5, 10, 20)


def fast(T):
    if len(T) < 20:
        return dict(n=len(T))
    ds = T.groupby("date").R.sum().reindex(days).fillna(0.0)
    sd = ds.std(ddof=1)
    return dict(n=len(T), r=T.R.mean(), t=ds.mean() / (sd / math.sqrt(len(ds))) if sd > 0 else np.nan,
                gd=(ds > 0).mean(), gross=T.gross.mean(), mm=T.mid_move.mean(), cost=T.cost.mean(), w=T.w.mean(),
                spr=T.spr_bps.mean(), r_lr8=T.R_lr8.mean(), tpd=len(T) / len(days),
                rL=T.R[T.side > 0].mean(), rS=T.R[T.side < 0].mean())


t0 = time.time()
sigs = {f: B.signal(R, *f) if f[1] is not None else B.signal(R, f[0]) for f in FAMS}
key = pd.Series(list(zip(R.date, R.sym)), index=R.index)
masks = {(s, K): key.isin(B.topk(R, s, K)).to_numpy() for s in B.SELS for K in KS}
rows = []
for (sel, K), (fam, win, H) in itertools.product(masks, itertools.product(FAMS, WINS, B.HOLDS)):
    s = np.where(masks[(sel, K)], sigs[fam], 0)
    m = masks[(sel, K)] & (R.g >= win[0]).to_numpy() & (R.g <= win[1]).to_numpy() & (s != 0)
    m &= np.isfinite(R[f"gL_{H}"]).to_numpy() & np.isfinite(R[f"gS_{H}"]).to_numpy()
    D = R[m].assign(side=s[m]).sort_values(["date", "sym", "g"]).drop_duplicates(["date", "sym"])
    T = B.price(D, H)
    rows.append(dict(sel=sel, K=K, fam=fam[0], k=fam[1], win=f"{win[0]}-{win[1]}", H=str(H), **fast(T)))
print("grid", len(rows), f"{time.time()-t0:.0f}s", flush=True)
E = pd.DataFrame(rows)
E.to_csv(L.HERE / "out/explore_fit.csv", index=False, float_format="%.5f")

# diagnostics: random entries (random time 09:45..15:00, random side) on in-play top-K names vs base names
diag = {}
rng = np.random.default_rng(1)
for H in B.HOLDS:
    for grp, msk in [("inplay_comp10", masks[("comp", 10)]), ("base", (R.kind == "base").to_numpy())]:
        D = R[msk & np.isfinite(R[f"gL_{H}"]).to_numpy()].copy()
        D = D.sample(frac=1, random_state=1).drop_duplicates(["date", "sym"])
        D["side"] = np.where(rng.random(len(D)) < 0.5, 1, -1)
        T = B.price(D, H)
        diag[f"{grp}|{H}"] = dict(n=len(T), r=T.R.mean(), cost_R=(T.cost / T.w).mean(), spread_R=(-T.spread / T.w).mean(),
                                  absmid_R=(T.mid_move.abs() / T.w).mean(), w=T.w.mean(), spr_bps=T.spr_bps.mean(),
                                  absmid_bps=T.mid_move.abs().mean(), cost_bps=T.cost.mean())
json.dump(diag, open(L.HERE / "out/fit_diag.json", "w"), indent=1)
print(pd.DataFrame(diag).T.round(4).to_string())
print(E.sort_values("t", ascending=False).head(40).round(3).to_string())
print("positive r:", int((E.r > 0).sum()), "of", len(E))
