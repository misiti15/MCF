# Educational only — not financial advice
"""KH-10 leak skeptic, step 2: the nine facts, s9 and the label y rebuilt with OWN code.
 - today's 09:30-09:49 facts and the label: from the RAW 1-minute Live session bar packs (re-downloaded, step 0);
   features read ONLY bars stamped before 09:50:00 ET, label extremes ONLY bars stamped at or after 09:50:00 ET
   (two physically separate frames; the decision reference is the last close before the decision minute).
 - prior-session facts (prev_close, atr14, adv20, vol20_mean20, prng, rr5, pdv): own rolling code on the builder's
   per-session daily reductions (scratch daily/*.parquet, sessions strictly BEFORE the scored one).
 - percentiles, s9 (KH-04 frozen weights), top-25 lists: own code.  E(s) membership is taken from the builder's
   universe files and checked separately (own eligibility mask from the same inputs).
Counts and numerical differences only; no outcome by any news fact is computed here.  Research only."""
import json, os
import numpy as np, pandas as pd

SCR = "/home/user/kh10-scratch"
RUN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(RUN, "skeptic_leak")
NINE = ["atr_pct", "ladv", "prng", "rr5", "pdv", "gap", "or20", "rvol20", "fo20"]

st = pd.read_csv(os.path.join(RUN, "build", "sessions.csv"))
good = st[st.good].session.astype(str).tolist()
scored = st[st.good & st.block10.isin(["dev", "holdout"])].session.astype(str).tolist()
assert len(scored) == 40 and max(scored) == "2026-12-23"
U = pd.concat([pd.read_parquet(f"{SCR}/universe10_dev.parquet"), pd.read_parquet(f"{SCR}/locked/universe10_holdout.parquet")],
              ignore_index=True)
U["session"] = U.session.astype(str); U["symbol"] = U.symbol.astype(str)

# ------------------------------------------------------------------ prior-session facts (own rolling code)
i0 = 0                                  # every good session from 2025-03-03 (locked block is not in the packs)
hist = good[i0: good.index(scored[-1]) + 1]
assert hist[0] >= "2025-03-03"
D = pd.concat([pd.read_parquet(f"{SCR}/daily/{s}.parquet", columns=["symbol", "open", "high", "low", "close", "dv", "vol20", "n20", "has_late5"])
               .assign(session=s, g=k) for k, s in enumerate(hist)], ignore_index=True)
D["symbol"] = D.symbol.astype(str)
D = D.sort_values(["symbol", "g"]).reset_index(drop=True)
gb = D.groupby("symbol", sort=False)
D["pc"] = gb.close.shift(1)
D["tr"] = np.fmax(D.high - D.low, np.fmax((D.high - D.pc).abs(), (D.low - D.pc).abs()))
gb = D.groupby("symbol", sort=False)
def prior_mean(col, n):  # mean of the n daily rows BEFORE this row (all n required)
    return gb[col].transform(lambda x: x.shift(1).rolling(n, min_periods=n).mean())
D["atr14"] = prior_mean("tr", 14); D["adv20"] = prior_mean("dv", 20); D["tr5"] = prior_mean("tr", 5)
D["v20m"] = prior_mean("vol20", 20); D["tr1"] = gb.tr.shift(1); D["dv1"] = gb.dv.shift(1)
P = D[D.session.isin(scored)].set_index(["session", "symbol"])

# ------------------------------------------------------------------ today's bars: raw packs
rows = []
for s in scored:
    m = pd.read_parquet(f"{SCR}/skl/raw/1min-{s}.parquet")
    et = m.ts.dt.tz_convert("America/New_York")
    assert (et.dt.strftime("%Y-%m-%d") == s).all()
    m["mm"] = (et.dt.hour * 60 + et.dt.minute - 570).to_numpy()
    m = m[(m.mm >= 0) & (m.mm < 390)].drop_duplicates(["symbol", "ts"], keep="last")
    m = m[m.low > 0]
    m["symbol"] = m.symbol.astype(str)
    names = set(U.symbol[U.session == s])
    m = m[m.symbol.isin(names)].sort_values(["symbol", "mm"])
    pre = m[m.mm < 20]           # bars stamped before 09:50:00  -> features
    post = m[m.mm >= 20]         # bars stamped at / after 09:50 -> label extremes
    g = pre.groupby("symbol")
    f = pd.DataFrame({"o930": g.open.first(), "hi20": g.high.max(), "lo20": g.low.min(), "vol20": g.volume.sum(),
                      "c950": g.close.last(), "n20": g.size(), "late5": g.mm.max() >= 15})
    # label: dense grids of the post frame; decision reference = last close before the decision minute
    syms = np.array(sorted(names)); ix = {a: k for k, a in enumerate(syms)}
    n = len(syms)
    H = np.full((n, 390), -np.inf); L = np.full((n, 390), np.inf); C = np.full((n, 390), np.nan)
    r = post.symbol.map(ix).to_numpy(); c = post.mm.to_numpy()
    H[r, c] = post.high.to_numpy(float); L[r, c] = post.low.to_numpy(float); C[r, c] = post.close.to_numpy(float)
    ref = f.c950.reindex(syms).to_numpy(float)       # last close before 09:50 (from the pre frame)
    best = {k: np.full(n, -np.inf) for k in ("u", "d", "pu", "pd")}
    for m0 in range(20, 331, 5):
        if m0 > 20:                                  # carry the reference forward with closes of bars 09:50 .. m0-1
            seg = C[:, m0 - 5:m0]
            has = ~np.isnan(seg)
            lastc = np.where(has.any(1), seg[np.arange(n), 4 - has[:, ::-1].argmax(1)], np.nan)
            ref = np.where(np.isnan(lastc), ref, lastc)
        k = min(m0 + 89, 384)
        cnt = np.isfinite(H[:, m0:k + 1]).sum(1)
        ok = (cnt >= 5) & np.isfinite(ref)
        up = H[:, m0:k + 1].max(1) - ref; dn = ref - L[:, m0:k + 1].min(1)
        for key, v in (("u", up), ("d", dn), ("pu", up / ref), ("pd", dn / ref)):
            v = np.where(ok, v, -np.inf)
            best[key] = np.maximum(best[key], v)
    f = f.reindex(syms)
    for k_, v in best.items():
        f["mv_" + k_] = np.where(np.isfinite(v), v, np.nan)
    f["session"] = s; f["symbol"] = syms
    rows.append(f.reset_index(drop=True))
    print(s, n, flush=True)
F = pd.concat(rows, ignore_index=True).set_index(["session", "symbol"])

# ------------------------------------------------------------------ assemble own universe on the builder's E(s) rows
O = U[["session", "symbol", "block10"]].copy()
k = pd.MultiIndex.from_frame(O[["session", "symbol"]])
for c in ("pc", "atr14", "adv20", "tr5", "v20m", "tr1", "dv1"):
    O[c] = P[c].reindex(k).to_numpy()
for c in F.columns:
    O[c] = F[c].reindex(k).to_numpy()
O["atr_pct"] = O.atr14 / O.pc; O["ladv"] = np.log(O.adv20); O["prng"] = O.tr1 / O.atr14; O["rr5"] = O.tr5 / O.atr14
O["pdv"] = O.dv1 / O.adv20; O["gap"] = (O.o930 - O.pc).abs() / O.atr14; O["or20"] = (O.hi20 - O.lo20) / O.atr14
O["rvol20"] = O.vol20 / O.v20m; O["fo20"] = (O.c950 - O.o930).abs() / O.atr14
gs = O.groupby("session")
for f_ in NINE:
    O[f_ + "_pr"] = gs[f_].transform(lambda v: (v.rank(method="average") - 0.5) / v.notna().sum()).fillna(0.5)
cf = json.load(open(os.path.join(RUN, "..", "2026-12-30-KH-repeat-movers", "frozen", "ranker_coefs.json")))["holdout"]["main"]["B"]
O["s9"] = cf["intercept"] + sum(cf["coef"][f_ + "_pr"] * O[f_ + "_pr"] for f_ in NINE)
O["mv_u_atr"] = O.mv_u / O.atr14; O["mv_d_atr"] = O.mv_d / O.atr14
def rk(col):  # 1 = largest, ties A-Z, NaN unranked
    t = O[["session", "symbol", col]].dropna().sort_values(["session", col, "symbol"], ascending=[True, False, True], kind="mergesort")
    return (t.groupby("session").cumcount() + 1).reindex(O.index).fillna(0).astype(int)
O["rank_u"], O["rank_d"], O["prank_u"], O["prank_d"] = rk("mv_u_atr"), rk("mv_d_atr"), rk("mv_pu"), rk("mv_pd")
O["y"] = O.rank_u.between(1, 25) | O.rank_d.between(1, 25)
O["y_pct"] = O.prank_u.between(1, 25) | O.prank_d.between(1, 25)
O["s9_rank"] = O.assign(_n=-O.s9).sort_values(["session", "_n", "symbol"], kind="mergesort").groupby("session").cumcount().add(1).reindex(O.index)
O.to_parquet(f"{SCR}/skl/own_universe.parquet", index=False)

# ------------------------------------------------------------------ compare with the builder
res = {"note": "Educational only - not financial advice. Own rebuild vs builder, 40 scored sessions; counts and numerical gaps only.",
       "rows": int(len(O)), "sessions": int(O.session.nunique())}
cmpc = {"prev_close": "pc", "atr14": "atr14", "adv20": "adv20", "vol20_mean20": "v20m", "o930": "o930", "hi20": "hi20", "lo20": "lo20",
        "vol20": "vol20", "c950": "c950", "mv_u_atr": "mv_u_atr", "mv_d_atr": "mv_d_atr", "s9": "s9"}
cmpc.update({f_: f_ for f_ in NINE}); cmpc.update({f_ + "_pr": f_ + "_pr" for f_ in NINE})
gaps = {}
for a, b in cmpc.items():
    x, y_ = U[a].to_numpy(float), O[b].to_numpy(float)
    rel = np.abs(x - y_) / np.maximum(np.abs(x), 1e-12)
    gaps[a] = {"max_rel_gap": float(np.nanmax(rel)), "rows_rel_gap_over_1e-9": int((rel > 1e-9).sum()),
               "nan_mismatch": int((np.isnan(x) != np.isnan(y_)).sum())}
res["gaps"] = gaps
for c in ("y", "y_pct"):
    res[c + "_rows_that_differ"] = {b: int((U[c].to_numpy(bool) != O[c].to_numpy(bool))[(U.block10 == b).to_numpy()].sum()) for b in ("dev", "holdout")}
res["y_movers_own"] = {b: int(O.y[O.block10 == b].sum()) for b in ("dev", "holdout")}
res["s9_rank_rows_that_differ"] = int((U.s9_rank.to_numpy() != O.s9_rank.to_numpy()).sum())
res["s9_top50_rows_that_differ"] = int(((U.s9_rank.to_numpy() <= 50) != (O.s9_rank.to_numpy() <= 50)).sum())
# own eligibility from the same inputs (coverage + prior-session floors; the break-hold screen is NOT rebuilt)
Dn = D[D.session.isin(scored)].copy()
Dn["nprior"] = gb.cumcount()[Dn.index]
base = (Dn.nprior >= 20) & (Dn.pc >= 5) & (Dn.atr14 / Dn.pc >= 0.01) & (Dn.adv20 >= 75e6) & (Dn.n20 >= 15) & Dn.has_late5
mine = set(map(tuple, Dn.loc[base, ["session", "symbol"]].to_numpy())); theirs = set(map(tuple, U[["session", "symbol"]].to_numpy()))
res["eligibility"] = {"builder_rows": len(theirs), "own_rows_without_break_hold_screen": len(mine), "builder_not_in_own": len(theirs - mine),
                      "own_not_in_builder_(break hold only)": len(mine - theirs)}
res["pre_0950_rows_missing_raw_bars"] = int(O.o930.isna().sum())
json.dump(res, open(os.path.join(OUT, "02_bars_rebuild.json"), "w"), indent=1)
print(json.dumps(res, indent=1))
