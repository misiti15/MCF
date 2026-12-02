"""ROUND 9 FIT exploration stage 2 (in sample only): relative-strength-vs-sector momentum / fade at a fixed decision
time on in-play names. z = rs_sec / (sigma30 x sqrt(minutes since open)); take the N largest |z| of the day's top-K
in-play names, side = sign(z) ('mom') or -sign(z) ('fade'), optional agreement filter |v6| >= k in that direction.
  python explore9b.py -> out/explore_fit_b.csv. Educational only - not financial advice."""
import itertools, math
import numpy as np, pandas as pd
import r9lib as L, book9 as B
R = B.prep(pd.read_parquet(L.DATA / "rows_FIT.parquet"))
R["z"] = R.rs_sec / (R.sig_bps / 1e4 * np.sqrt(R.g))
days = sorted(R.date.unique())
key = pd.Series(list(zip(R.date, R.sym)), index=R.index)
rows = []
for sel, K in itertools.product(("comp", "agap", "rv15"), (10, 20)):
    M = R[key.isin(B.topk(R, sel, K))]
    for g, d, k, H, N in itertools.product((60, 120, 180, 240, 270), ("mom", "fade"), (0, 4, 5), (60, 120, "close"), (2, 5, 10)):
        S = M[(M.g == g) & np.isfinite(M[f"gL_{H}"]) & np.isfinite(M[f"gS_{H}"]) & np.isfinite(M.z)]
        side = np.sign(S.z) * (1 if d == "mom" else -1)
        ok = (np.sign(S.v6) * np.sign(S.z) * S.v6.abs() >= k) if k else np.ones(len(S), bool)
        S = S[ok].assign(side=side[ok], az=S.z.abs()[ok])
        S = S.sort_values(["date", "az"], ascending=[True, False]).groupby("date").head(N)
        S = S[S.side != 0]
        T = B.price(S, H)
        if len(T) < 20:
            rows.append(dict(sel=sel, K=K, g=g, d=d, k=k, H=str(H), N=N, n=len(T))); continue
        ds = T.groupby("date").R.sum().reindex(days).fillna(0.0)
        rows.append(dict(sel=sel, K=K, g=g, d=d, k=k, H=str(H), N=N, n=len(T), r=T.R.mean(),
                         t=ds.mean() / ds.std() * math.sqrt(len(ds)), gd=(ds > 0).mean(), gross=T.gross.mean(),
                         mm=T.mid_move.mean(), cost=T.cost.mean(), r_lr8=T.R_lr8.mean(), tpd=len(T) / len(days),
                         rL=T.R[T.side > 0].mean(), rS=T.R[T.side < 0].mean()))
E = pd.DataFrame(rows)
E.to_csv(L.HERE / "out/explore_fit_b.csv", index=False, float_format="%.5f")
print(len(E), "positive", int((E.r > 0).sum()))
print(E.sort_values("t", ascending=False).head(30).round(3).to_string())
