"""A22 cost refresh - independent check of track t3_refit. Live (paper, run 1), costs in. Research only.
Educational only - not financial advice.
Own code from the RAW pack (live.parquet + exitbars.parquet): cleaning re-implemented from the description in
research/primshorts_1126/calib_live.py, own OLS, own session bootstrap. Nothing is imported from build/ or t3_refit/.
Run: python check.py  -> check_result.json, check_cells.csv
"""
import json, os
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
PACK = "/tmp/claude-0/-home-user-MCF/2d099b3b-c492-519d-ae2f-4a83d6a91648/scratchpad/pack"
FROZEN = json.load(open(HERE + "/../../../primshorts_1126/cells_live.json"))
KINDMAP = {"stop": "stop", "target": "target", "flatten": "market", "timestop": "market", "spy_exit": "market"}
EDGES = [5, 10, 20, 50, 100]; NAMES = ["5-10", "10-20", "20-50", "50-100", "100+"]


def clean():
    t = pd.read_parquet(PACK + "/live.parquet")
    x = pd.read_parquet(PACK + "/exitbars.parquet").drop_duplicates("k")
    t = t.merge(x, on="k", how="left")
    t["kind"] = t.exit_reason.map(KINDMAP)
    keep = t.ref_price.notna() & t.bar_time.notna() & (~t.multi_part) & t.kind.notna()
    keep &= ((t.entry - t.ref_price).abs() / t.ref_price <= 0.02) & (t.ref_price >= 5)
    sm = t.kind.isin(["stop", "market"])
    keep &= (~sm) | t.x_open.notna()
    risk = (t.ref_price - t.stop).abs()
    keep &= risk > 0
    bad = sm & ((t.x_open / t.exit - 1).abs() > 0.10)
    moved = (t.kind == "stop") & (t.side * (t.stop - t.exit) < -0.25 * risk)
    t = t[keep & ~bad & ~moved].copy()
    t["risk"] = (t.ref_price - t.stop).abs()
    s, p, sh = t.side.to_numpy(), t.ref_price.to_numpy(), t.shares.abs().to_numpy()
    xo, st, ex = t.x_open.to_numpy(), t.stop.to_numpy(), t.exit.to_numpy()
    eng = np.where(np.isnan(xo), st, np.where(s > 0, np.fmin(xo, st), np.fmax(xo, st)))
    k = t.kind.to_numpy()
    xslip = np.where(k == "stop", s * (eng - ex), np.where(k == "market", s * (xo - ex), 0.0))
    cost = s * (t.entry.to_numpy() - p) + t.lr8_entry_usd.to_numpy() / sh + xslip \
        + (t.lr8_usd.to_numpy() - t.lr8_entry_usd.to_numpy()) / sh + np.where(s < 0, 1.2e-4 * p, 0.0)
    t["real_R"] = cost / t.risk.to_numpy()
    t["w"] = t.risk / t.ref_price * 1e4
    t["pb"] = np.array(NAMES)[np.searchsorted(EDGES, p, side="right") - 1]
    t["cell"] = t.pb + "|" + t.kind
    return t


def fit(g):
    lo, hi = g.real_R.quantile([0.01, 0.99]); y = g.real_R.clip(lo, hi)
    out = {}
    def ols(i):
        X = np.column_stack([1 / g.w[i].to_numpy(), np.ones(int(i.sum()))])
        a, b = np.linalg.lstsq(X, y[i].to_numpy(), rcond=None)[0]
        return [float(a), float(b), int(i.sum())]
    for kd in ("stop", "market", "target"):
        out["*|" + kd] = ols(g.kind == kd)
    for c, n in g.cell.value_counts().items():
        if n >= 50: out[c] = ols(g.cell == c)
    return out, (float(lo), float(hi))


def pred(cells, g):
    ab = np.array([cells.get(c, cells["*|" + k])[:2] for c, k in zip(g.cell, g.kind)])
    return ab[:, 0] / g.w.to_numpy() + ab[:, 1]


def main():
    t = clean()
    FIT = t[t.date <= "2026-11-25"]; TEST = t[(t.date >= "2026-12-02") & (t.date <= "2026-12-31")].copy()
    GAP = t[(t.date > "2026-11-25") & (t.date < "2026-12-02")]
    R = {"label": "Live (paper, run 1), costs in. Educational only - not financial advice.",
         "rows": {"FIT": len(FIT), "GAP": len(GAP), "TEST": len(TEST), "FIT_first": FIT.date.min(), "FIT_last": FIT.date.max()}}
    lo, hi = [float(v) for v in FIT.real_R.quantile([0.01, 0.99])]
    R["A1_bounds"] = [lo, hi]
    dates = sorted(TEST.date.unique()); R["test_sessions"] = len(dates)
    d1, d2 = dates[:11], dates[11:]
    h1 = TEST[TEST.date.isin(d1)].copy(); h2 = TEST[TEST.date.isin(d2)].copy()
    R["halves"] = {"fit": [d1[0], d1[-1], len(d1), len(h1)], "score": [d2[0], d2[-1], len(d2), len(h2)]}
    assert max(d1) < min(d2)                                   # no lookahead: every fit date precedes every scored date
    c1, own = fit(h1); R["refit_own_clip"] = own
    R["refit_fallback_cells"] = sorted(set(h2.cell) - set(c1))
    h2["y"] = h2.real_R.clip(lo, hi)
    h2["Ef"] = pred(FROZEN, h2) - h2.y; h2["Er"] = pred(c1, h2) - h2.y
    h2["pf"] = pred(FROZEN, h2); h2["pr"] = pred(c1, h2)
    R["clip_share_score"] = [float((h2.real_R < lo).mean()), float((h2.real_R > hi).mean())]
    R["refit_insample_E"] = float((pred(c1, h1) - h1.real_R.clip(lo, hi)).mean())
    prim = [c for c, n in TEST.cell.value_counts().items() if n >= 200]        # A4 by count
    R["primary_cells_n"] = len(prim)

    di = {d: i for i, d in enumerate(dates)}
    rng = np.random.default_rng(20270101)
    D21 = rng.integers(0, 21, size=(2000, 21))                                 # A3: the 21 TEST dates
    D10 = np.random.default_rng(20270101).integers(11, 21, size=(2000, 10))    # alt: the 10 scored dates directly

    def agg(g):
        S = np.zeros((21, 2)); N = np.zeros(21)
        for d, q in g.groupby("date"):
            S[di[d]] = [q.Ef.sum(), q.Er.sum()]; N[di[d]] = len(q)
        return S, N

    def boot(g, D):
        S, N = agg(g)
        with np.errstate(invalid="ignore", divide="ignore"):
            return S[D].sum(1) / N[D].sum(1)[:, None]

    def tstat(g, c):
        m = g.groupby("date")[c].mean()
        return float(m.mean() / (m.std(ddof=1) / np.sqrt(len(m))))

    groups = {"POOLED": h2, "long": h2[h2.side > 0], "short": h2[h2.side < 0]}
    for c in [f"{p}|{k}" for p in NAMES for k in ("stop", "market", "target")]:
        groups[c] = h2[h2.cell == c]
    rows = []; B21 = {}; B10 = {}
    for name, g in groups.items():
        b = boot(g, D21); B21[name] = b; B10[name] = boot(g, D10)
        isprim = name in prim or name in ("long", "short")
        rows.append(dict(cell=name, primary=isprim, n_fit=int((h1.cell == name).sum()) if "|" in name else (len(h1) if name == "POOLED" else int((h1.side > 0).sum() if name == "long" else (h1.side < 0).sum())),
                         n=len(g), in_mean=isprim and len(g) >= 100, real=g.y.mean(), Ef=g.Ef.mean(), Er=g.Er.mean(),
                         Ef_lo=np.nanpercentile(b[:, 0], 5), Ef_hi=np.nanpercentile(b[:, 0], 95),
                         Er_lo=np.nanpercentile(b[:, 1], 5), Er_hi=np.nanpercentile(b[:, 1], 95),
                         Ef_t=tstat(g, "Ef"), Er_t=tstat(g, "Er"), closer=abs(g.Er.mean()) < abs(g.Ef.mean())))
    H = pd.DataFrame(rows)
    H.round(5).to_csv(HERE + "/check_cells.csv", index=False)
    p = H[H.cell == "POOLED"].iloc[0]
    R["pooled"] = dict(n=int(p.n), realised=float(p.real), frozen_pred=float(h2.pf.mean()), refit_pred=float(h2.pr.mean()),
                       Ef=float(p.Ef), Ef_rng=[float(p.Ef_lo), float(p.Ef_hi)], Ef_t=float(p.Ef_t),
                       Er=float(p.Er), Er_rng=[float(p.Er_lo), float(p.Er_hi)], Er_t=float(p.Er_t),
                       share_abs_not_larger_21=float((np.abs(B21["POOLED"][:, 1]) <= np.abs(B21["POOLED"][:, 0])).mean()),
                       share_abs_not_larger_10=float((np.abs(B10["POOLED"][:, 1]) <= np.abs(B10["POOLED"][:, 0])).mean()),
                       Ef_rng_10=[float(v) for v in np.percentile(B10["POOLED"][:, 0], [5, 95])],
                       Er_rng_10=[float(v) for v in np.percentile(B10["POOLED"][:, 1], [5, 95])])

    def mabs(sel, B, redraw_weights=False):
        w = sel.n.to_numpy(float)
        mf = float((sel.Ef.abs() * w).sum() / w.sum()); mr = float((sel.Er.abs() * w).sum() / w.sum())
        bf = np.nansum(np.stack([np.abs(B[c][:, 0]) for c in sel.cell], 1) * w, 1) / w.sum()
        br = np.nansum(np.stack([np.abs(B[c][:, 1]) for c in sel.cell], 1) * w, 1) / w.sum()
        fall = 1 - br / bf
        return dict(cells=len(sel), frozen=mf, refit=mr, fall_pct=100 * (1 - mr / mf),
                    fall_rng=[float(100 * v) for v in np.percentile(fall, [5, 95])],
                    share_fall_ge25=float((fall >= .25).mean()), share_lower=float((br < bf).mean()))
    sel = H[H.in_mean]
    R["mean_abs_primary_21dates"] = mabs(sel, B21)
    R["mean_abs_primary_10dates"] = mabs(sel, B10)
    R["mean_abs_pricekind_21dates"] = mabs(sel[sel.cell.str.contains("|", regex=False)], B21)
    allprim = H[H.primary]                                       # PREREG wording: all primary cells, no 100 floor
    R["mean_abs_all15_primary_no_floor"] = mabs(allprim, B21)
    eq = sel                                                     # unweighted reading of "mean |E| over the primary cells"
    R["mean_abs_primary_unweighted"] = dict(frozen=float(eq.Ef.abs().mean()), refit=float(eq.Er.abs().mean()),
                                            fall_pct=float(100 * (1 - eq.Er.abs().mean() / eq.Ef.abs().mean())))
    R["closer_count"] = [int(sel.closer.sum()), len(sel)]
    m = R["mean_abs_primary_21dates"]
    R["better"] = bool(m["fall_pct"] >= 25 and abs(p.Er) <= abs(p.Ef))
    # refit cell flags by the study's cell rule (|E| > 0.03R and range excludes zero)
    R["refit_cells_over_0p03_range_excl_zero"] = [r.cell for r in H.itertuples() if r.primary and abs(r.Er) > 0.03 and (r.Er_lo > 0 or r.Er_hi < 0)]
    R["frozen_cells_over_0p03_range_excl_zero"] = [r.cell for r in H.itertuples() if r.primary and abs(r.Ef) > 0.03 and (r.Ef_lo > 0 or r.Ef_hi < 0)]
    # holiday weeks in the scoring half
    R["score_sessions_in_holiday_weeks"] = int(sum(d >= "2026-12-21" for d in d2))
    # all-TEST candidate: compare with the track's file, and movement on the TEST mix
    call, _ = fit(TEST)
    cand = json.load(open(HERE + "/../t3_refit/cells_candidate_UNVALIDATED.json"))
    R["candidate_max_abs_coef_diff"] = float(max(abs(call[k][j] - cand[k][j]) for k in call for j in (0, 1)))
    R["candidate_same_keys"] = sorted(k for k in cand if not k.startswith("_")) == sorted(call)
    dlt = pred(call, TEST) - pred(FROZEN, TEST)
    R["allTEST_minus_frozen_TESTmix"] = [float(dlt.mean()), float(np.abs(dlt).mean())]
    c2, _ = fit(h2)
    d21 = pred(c2, TEST[TEST.cell.isin(c2) | True]) - pred(c1, TEST)
    R["h2_minus_h1_TESTmix"] = [float(d21.mean()), float(np.abs(d21).mean())]
    # cost level at the FIT-window median width per cell
    wm = FIT.groupby("cell").w.median(); km = FIT.groupby("kind").w.median()
    lev = []
    for c in sorted(set(call) | set(c1)):
        w0 = km[c[2:]] if c.startswith("*") else wm[c]
        f = lambda cc: (cc[c][0] / w0 + cc[c][1]) if c in cc else np.nan
        lev.append(dict(cell=c, frozen=f(FROZEN), allTEST=f(call), h1=f(c1), h2=f(c2),
                        a_ratio=(c2[c][0] / c1[c][0]) if c in c1 and c in c2 else np.nan))
    L = pd.DataFrame(lev); L["chg"] = L.allTEST - L.frozen; L["h2_h1"] = L.h2 - L.h1
    L.round(4).to_csv(HERE + "/check_levels.csv", index=False)
    both = L[~L.cell.str.startswith("*") & L.h1.notna() & L.h2.notna()]
    R["halves_level"] = dict(cells=len(both), mean_abs=float(both.h2_h1.abs().mean()),
                             mean_abs_ex_5_10_stop=float(both[both.cell != "5-10|stop"].h2_h1.abs().mean()),
                             within_0p03=int((both.h2_h1.abs() <= 0.03).sum()), max=float(both.h2_h1.abs().max()),
                             a_ratio_min=float(both.a_ratio.min()), a_ratio_max=float(both.a_ratio.max()),
                             a_lower=int((both.a_ratio < 1).sum()))
    R["allTEST_n"] = {k: call[k][2] for k in ("*|stop", "*|market", "*|target")}
    json.dump(R, open(HERE + "/check_result.json", "w"), indent=1)
    pd.set_option("display.width", 250)
    print(json.dumps(R, indent=1)); print(H.round(4).to_string()); print(L.round(4).to_string())


if __name__ == "__main__":
    main()
