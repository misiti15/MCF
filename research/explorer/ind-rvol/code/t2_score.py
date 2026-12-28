"""Scoring half of t2.py (PREREG.md T2): paired skills, splits, top-40 per bar, bounce check, forward check. Educational only."""
import json, sys
import numpy as np, pandas as pd
from ielib import sig, logit, bl, skill, ece, TOD
FULL_MONTHS = 15

def paired(p, q, y, day, **kw):
    """skill of p over q (Brier and log-loss), 95% and 97.5% CI, day-clustered"""
    a, b = bl(p.astype(float), y), bl(q.astype(float), y); r = dict(kw)
    for k, n in enumerate(("brier", "logloss")):
        s = skill(a[k], b[k], day); r.update({f"{n}_{x}": s[x] for x in ("skill", "se", "t", "lo", "hi", "days_better", "wo_best_day", "best_day_share")}); r[f"{n}_lo975"], r[f"{n}_hi975"] = s["skill"] - 2.2414 * s["se"], s["skill"] + 2.2414 * s["se"]
    r.update(days=s["days"], n=s["n"]); return r

def rate(x, day):
    """mean of x in pp with a day-clustered SE, t"""
    u, k = np.unique(day, return_inverse=True); d, n = np.bincount(k, x), np.bincount(k); m = d.sum() / n.sum(); e = d - m * n; se = np.sqrt((e ** 2).sum() * len(u) / max(len(u) - 1, 1)) / n.sum(); j = np.argmax(d); return 100 * m, 100 * se, m / se if se > 0 else np.nan, 100 * (d.sum() - d[j]) / (n.sum() - n[j])

def top40(p, bar):
    c = np.abs(p - .5); o = np.lexsort((-c, bar)); b = bar[o]; f = np.r_[0, np.flatnonzero(b[1:] != b[:-1]) + 1]; r = np.arange(len(o)) - np.repeat(f, np.diff(np.r_[f, len(o)])); m = np.zeros(len(p), bool); m[o[r < 40]] = True; return m

def hits(p, y, day, **kw):
    """hit rate against the set's own majority side (picked in hindsight, so a hard bar)"""
    h = (p > .5) == (y > .5); up = y.mean(); maj = (y > .5) if up > .5 else (y < .5); e = rate(h.astype(float) - maj, day); return dict(kw, n=len(y), hit=100 * h.mean(), majority=100 * maj.mean(), edge_pp=e[0], edge_se=e[1], edge_t=e[2], edge_wo_best_day=e[3], up_rate=100 * up, ece=100 * ece(p, y))

def score(pk, lv, OUT, RES):
    mons = sorted(f.stem[4:] for f in OUT.glob("idx_*.npy")); meta = {m: json.load(open(OUT / f"meta_{m}.json")) for m in mons}; assert len(mons) == 16
    idx = np.concatenate([np.load(OUT / f"idx_{m}.npy") for m in mons]); L = lambda v: np.concatenate([np.load(OUT / f"{v}_{m}.npy") for m in mons])
    V = ["FULL", "NOVOL", "PLUS", "L-FULL", "L-level", "L-setup5m", "L-signed", "L-market", "PLACEBO"]; P = {v: L(v) for v in V}; y = pk.y[idx].astype(float); day = pk.dayof(idx); mon = pk.month[day]; tod = pk.tod(idx); bar = idx // len(pk.sym)
    base = np.concatenate([np.full(meta[m]["test"], meta[m]["base"]) for m in mons]); assert all(np.isfinite(x).all() for x in P.values())
    j = pk.sym.index("SPY"); c = np.load(pk.d / "raw_c.npy", mmap_mode="r")[:, :, j]; o = np.load(pk.d / "raw_o.npy", mmap_mode="r")[:, 0, j]; td = np.unique(day); rs = np.array([(lambda x: x[np.isfinite(x)][-1])(c[d]) / o[d] - 1 for d in td]); dt = np.full(len(pk.dates), -1); dt[td] = np.digitize(rs, np.quantile(rs, [1 / 3, 2 / 3])); dt = dt[day]; DT = ["SPY down day", "SPY flat day", "SPY up day"]
    pd.DataFrame(meta.values()).to_csv(RES / "t2_folds.csv", index=False)
    PAIRS = [("PLUS", "FULL"), ("FULL", "NOVOL")] + [(g, "L-FULL") for g in V[4:8]] + [("PLACEBO", "FULL"), ("PLUS", "PLACEBO")]; out = [paired(P[a], P[b], y, day, cmp=f"{a} over {b}", label="M1") for a, b in PAIRS] + [paired(P[v], base, y, day, cmp=f"{v} over base rate", label="M1") for v in V]
    B = {v: L("bc_" + v) for v in V[:3]}; ok = np.isfinite(B["FULL"]); yb = (pk.skip[idx] > 0).astype(float); bb = np.concatenate([np.full(meta[m]["test"], json.load(open(OUT / f"bc_meta_{m}.json"))["base"]) for m in mons])
    out += [paired(B[a][ok], B[b][ok], yb[ok], day[ok], cmp=f"{a} over {b}", label="first-minute (bounce check)") for a, b in PAIRS[:2]] + [paired(B["FULL"][ok], bb[ok], yb[ok], day[ok], cmp="FULL over base rate", label="first-minute (bounce check)")]
    ch = pk.ret[1][idx] != 0; tb = np.concatenate([np.full(meta[m]["test"], np.load(OUT / f"tb_{m}.npy")[0]) for m in mons])                      # tie check: rows with a changed close, one logit shift per version and month
    def shift(p):
        o = np.full(len(p), np.nan)
        for m in mons:
            k = (mon == m) & ch; z, a = logit(p[k].astype(float)), 0.
            for _ in range(30): q = sig(z + a); a -= (q.mean() - tb[k][0]) / (q * (1 - q)).mean()
            o[k] = sig(z + a)
        return o[ch]
    C_ = {v: shift(P[v]) for v in V[:3]}; out += [paired(C_[a], C_[b], y[ch], day[ch], cmp=f"{a} over {b}", label="changed closes only (tie check)") for a, b in PAIRS[:2]] + [paired(C_["FULL"], tb[ch], y[ch], day[ch], cmp="FULL over base rate", label="changed closes only (tie check)")]
    R = pd.DataFrame(out); R.to_csv(RES / "t2_paired.csv", index=False, float_format="%.6f")
    sp, hh = [], []; T4 = {v: top40(P[v], bar) for v in V}
    S = [("all", "all", np.ones(len(y), bool))] + [("time", TOD[k], tod == k) for k in range(5)] + [("day type", DT[k], dt == k) for k in range(3)]
    for a, b, k in S:
        for u, w in PAIRS[:2]: sp.append(paired(P[u][k], P[w][k], y[k], day[k], cmp=f"{u} over {w}", split=a, value=b))
        for v in V[:3] if a != "all" else V:
            hh.append(hits(P[v][k], y[k], day[k], version=v, subset="all rows", split=a, value=b)); q = k & T4[v]; hh.append(hits(P[v][q], y[q], day[q], version=v, subset="top 40 per bar", split=a, value=b))
    pd.DataFrame(sp).to_csv(RES / "t2_splits.csv", index=False, float_format="%.6f"); H = pd.DataFrame(hh); H.to_csv(RES / "t2_hits.csv", index=False, float_format="%.4f")
    # paired hit-rate gaps between versions on all rows
    g = [dict(cmp=f"{a} minus {b}", **dict(zip(("pp", "se", "t", "wo_best_day"), rate(((P[a] > .5) == (y > .5)).astype(float) - ((P[b] > .5) == (y > .5)), day)))) for a, b in PAIRS[:2]]; pd.DataFrame(g).to_csv(RES / "t2_hit_gaps.csv", index=False, float_format="%.4f")
    M = pd.DataFrame([paired(P[a][mon == m], P[b][mon == m], y[mon == m], day[mon == m], cmp=f"{a} over {b}", month=m) for a, b in PAIRS[:2] for m in mons]); M.to_csv(RES / "t2_months.csv", index=False, float_format="%.6f")
    # forward check on the real live p_v2, December fold
    ix = np.load(OUT / "idx_2026-12.npy"); D = {v: np.load(OUT / f"{v}_2026-12.npy") for v in ("PLUS", "FULL")}; pos = np.searchsorted(ix, lv.row); pos = np.minimum(pos, len(ix) - 1); k = (ix[pos] == lv.row.to_numpy()) & np.isfinite(lv.outcome); l = lv[k]; pos = pos[k]
    pv = l.p_v2.to_numpy(float); q = sig(logit(pv) + logit(D["PLUS"][pos].astype(float)) - logit(D["FULL"][pos].astype(float))); yy = l.outcome.to_numpy(float); dd = l.row.to_numpy() // (121 * len(pk.sym)); f = paired(q, pv, yy, dd, cmp="p_v2 + (PLUS - FULL) over p_v2", label="Live guesses 12-10..12-24")
    print("forward check SE (pp of Brier skill):", round(f["brier_se"], 5)); f.update(corr_full_live=np.corrcoef(D["FULL"][pos], pv)[0, 1], hit_live=100 * ((pv > .5) == (yy > .5)).mean(), hit_plus=100 * ((q > .5) == (yy > .5)).mean(), majority=100 * max(yy.mean(), 1 - yy.mean()), dropped=int((~k).sum())); pd.DataFrame([f]).to_csv(RES / "t2_forward.csv", index=False, float_format="%.6f")
    pd.set_option("display.width", 250, "display.max_columns", 50); C = ["cmp", "label", "brier_skill", "brier_lo", "brier_hi", "brier_lo975", "brier_hi975", "brier_t", "brier_wo_best_day", "brier_best_day_share", "logloss_skill", "logloss_lo", "logloss_hi", "n", "days"]
    print(R[C].round(5).to_string()); print(pd.DataFrame(sp)[["cmp", "split", "value", "brier_skill", "brier_lo", "brier_hi", "logloss_skill", "n"]].round(5).to_string()); print(H.round(3).to_string()); print(g); print(M[["cmp", "month", "brier_skill", "brier_lo", "brier_hi", "logloss_skill"]].round(5).to_string())
    for a, b in PAIRS[:2]: z = M[(M.cmp == f"{a} over {b}")].iloc[:FULL_MONTHS]; print(a, b, "full months positive", (z.brier_skill > 0).sum(), "of", len(z))
    print(pd.Series(f).to_string())
