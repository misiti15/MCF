"""A22 cost refresh - independent check of track t4_backtest_move. Educational only - not financial advice.
Live (paper, run 1), costs in. Built from the RAW pack (live.parquet + exitbars.parquet); the cleaning of
research/primshorts_1126/calib_live.py prep() is re-written here; no track or builder code is imported.
Usage: python check.py [PACK_DIR]"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
PACK = sys.argv[1] if len(sys.argv) > 1 else "/tmp/claude-0/-home-user-MCF/2d099b3b-c492-519d-ae2f-4a83d6a91648/scratchpad/pack"
FROZEN = json.load(open(HERE + "/../../../primshorts_1126/cells_live.json"))
KMAP = {"stop": "stop", "target": "target", "flatten": "market", "timestop": "market", "spy_exit": "market"}
PBL = ["5-10", "10-20", "20-50", "50-100", "100+"]; KINDS = ["stop", "market", "target"]

# ---------- cleaning (own code) ----------
d = pd.read_parquet(PACK + "/live.parquet").merge(pd.read_parquet(PACK + "/exitbars.parquet").drop_duplicates("k"), on="k", how="left")
d["kind"] = d.exit_reason.map(KMAP)
ok = d.ref_price.notna() & d.bar_time.notna() & ~d.multi_part & d.kind.notna()
ok &= ((d.entry - d.ref_price).abs() / d.ref_price <= 0.02) & (d.ref_price >= 5)
ok &= (d.kind == "target") | d.x_open.notna()
d["risk"] = (d.ref_price - d.stop).abs(); ok &= d.risk > 0
sm = d.kind.isin(["stop", "market"])
ok &= ~(sm & ((d.x_open / d.exit - 1).abs() > 0.10))
ok &= ~((d.kind == "stop") & (d.side * (d.stop - d.exit) < -0.25 * d.risk))
d = d[ok].copy()
assert d.k.is_unique
sh = d.shares.abs()
engine = np.where(d.side > 0, np.minimum(d.x_open, d.stop), np.maximum(d.x_open, d.stop))
xs = np.select([d.kind == "stop", d.kind == "market"], [d.side * (engine - d.exit), d.side * (d.x_open - d.exit)], 0.0)
d["ent_R"] = (d.side * (d.entry - d.ref_price) + d.lr8_entry_usd / sh) / d.risk
d["ext_R"] = (xs + (d.lr8_usd - d.lr8_entry_usd) / sh) / d.risk
d["real_R"] = d.ent_R + d.ext_R + np.where(d.side < 0, 1.2e-4 * d.ref_price, 0) / d.risk
d["w"] = d.risk / d.ref_price * 1e4
d["pb"] = pd.cut(d.ref_price, [5, 10, 20, 50, 100, 1e9], labels=PBL, right=False).astype(str)
d["cell"] = d.pb + "|" + d.kind
d["win"] = np.where(d.date <= "2026-11-25", "FIT", np.where(d.date <= "2026-12-01", "GAP", "TEST"))


def pred(cells, g):
    ab = np.array([cells.get(c, cells["*|" + k])[:2] for c, k in zip(g.cell, g.kind)])
    return ab[:, 0] / g.w.to_numpy() + ab[:, 1]


def ols_cells(g, floor=50):
    lo, hi = g.real_R.quantile([.01, .99]); y = g.real_R.clip(lo, hi)
    out = {}
    def f(ix):
        X = np.c_[1 / g.w[ix].to_numpy(), np.ones(ix.sum())]
        a, b = np.linalg.lstsq(X, y[ix].to_numpy(), rcond=None)[0]; return [float(a), float(b), int(ix.sum())]
    for k in KINDS: out["*|" + k] = f(g.kind == k)
    for c in sorted(g.cell.unique()):
        if (g.cell == c).sum() >= floor: out[c] = f(g.cell == c)
    return out


d["froz"] = pred(FROZEN, d)
F, G, T = (d[d.win == w].copy() for w in ("FIT", "GAP", "TEST"))
R = {"rows": {w: int(len(x)) for w, x in (("FIT", F), ("GAP", G), ("TEST", T))},
     "dates": {w: [x.date.min(), x.date.max(), int(x.date.nunique())] for w, x in (("FIT", F), ("GAP", G), ("TEST", T))}}
LO, HI = F.real_R.quantile([.01, .99]); R["winsor"] = [float(LO), float(HI)]
for x in (F, G, T): x["mv"] = x.real_R.clip(LO, HI) - x.froz        # realised - frozen = -E
R["clip_share"] = {w: [float((x.real_R < LO).mean()), float((x.real_R > HI).mean())] for w, x in (("FIT", F), ("TEST", T))}
R["fit_in_sample_mv"] = float(F.mv.mean())

# ---------- session-clustered bootstrap (own code; 21 dates, 2,000 draws, 5/95) ----------
DATES = sorted(T.date.unique())


def boot(g, col="mv", seed=20270101):
    s = g.groupby("date")[col].sum().reindex(DATES, fill_value=0.0).to_numpy()
    n = g.groupby("date")[col].size().reindex(DATES, fill_value=0).to_numpy()
    rng = np.random.default_rng(seed); vals = []
    for _ in range(2000):
        i = rng.choice(len(DATES), len(DATES)); nn = n[i].sum()
        if nn: vals.append(s[i].sum() / nn)
    pm = g.groupby("date")[col].mean()
    return dict(n=int(len(g)), mean=round(float(g[col].mean()), 4), lo=round(float(np.percentile(vals, 5)), 4),
                hi=round(float(np.percentile(vals, 95)), 4), t_day=round(float(pm.mean() / (pm.std(ddof=1) / np.sqrt(len(pm)))), 2),
                lo_seed2=round(float(np.percentile(boot_raw(s, n, 7), 5)), 4), hi_seed2=round(float(np.percentile(boot_raw(s, n, 7), 95)), 4))


def boot_raw(s, n, seed):
    rng = np.random.default_rng(seed); i = rng.integers(0, len(s), (2000, len(s)))
    N = n[i].sum(1); return (s[i].sum(1) / np.where(N == 0, np.nan, N))[N > 0]


T["sd"] = np.where(T.side > 0, "long", "short"); T["grp"] = np.where(T.account == "graveyard", "Graveyard", "Testing")
C = {"ALL": boot(T)}
for k in KINDS: C[k] = boot(T[T.kind == k])
for s in ("long", "short"): C[s] = boot(T[T.sd == s])
for g in ("Testing", "Graveyard"): C[g] = boot(T[T.grp == g])
for p in PBL:
    for k in KINDS: C[f"{p}|{k}"] = boot(T[T.cell == f"{p}|{k}"])
R["cells"] = C
# A5(b)-style robustness of the pooled number and of the long side: without the most extreme session
for lab, g in (("ALL", T), ("long", T[T.sd == "long"]), ("short", T[T.sd == "short"]), ("stop", T[T.kind == "stop"])):
    pm = g.groupby("date").mv.mean(); ex = (pm - g.mv.mean()).abs().idxmax()
    R.setdefault("wo_extreme_day", {})[lab] = dict(day=ex, mean_wo=round(float(g[g.date != ex].mv.mean()), 4),
                                                   days_pos=int((pm > 0).sum()), days=int(len(pm)), median_day=round(float(pm.median()), 4))
R["no_1224"] = round(float(T[T.date != "2026-12-24"].mv.mean()), 4)
R["own_clip"] = round(float((T.real_R.clip(*T.real_R.quantile([.01, .99])) - T.froz).mean()), 4)
R["no_clip"] = round(float((T.real_R - T.froz).mean()), 4)

# ---------- mixes ----------
cellmv = T.groupby("cell").mv.mean()
def cw(x): return float((cellmv.reindex(x.cell.value_counts().index) * x.cell.value_counts(normalize=True)).sum())
cand = ols_cells(T)
for x in (F, T): x["cmv"] = pred(cand, x) - x.froz
def ab(c, p, k): return c.get(f"{p}|{k}", c["*|" + k])[:2]
def gm(p, k, w): return ab(cand, p, k)[0] / w + ab(cand, p, k)[1] - ab(FROZEN, p, k)[0] / w - ab(FROZEN, p, k)[1]
g4 = [gm(p, k, w) for p in PBL for k in KINDS for w in (35, 75, 150, 300)]
rows8 = []
for p in PBL:
    for k in KINDS:
        wv = T[T.cell == f"{p}|{k}"].w
        for w in (25, 50, 75, 100, 150, 200, 300, 500):
            rows8.append((p, k, w, gm(p, k, w), int(((wv >= w / 1.25) & (wv < w * 1.25)).sum())))
g8 = pd.DataFrame(rows8, columns=["p", "k", "w", "mv", "near"]); sup = g8[g8.near >= 30]
R["mix"] = dict(real_FIT=round(cw(F), 4), real_TEST=round(float(T.mv.mean()), 4), real_even=round(float(cellmv.mean()), 4),
                real_FIT_long=round(cw(F[F.side > 0]), 4), real_FIT_short=round(cw(F[F.side < 0]), 4),
                cand_FIT=round(float(F.cmv.mean()), 4), cand_TEST=round(float(T.cmv.mean()), 4), cand_even_A12=round(float(np.mean(g4)), 4),
                cand_even_8w=round(float(g8.mv.mean()), 4), cand_supported=round(float(sup.mv.mean()), 4), n_supported=int(len(sup)),
                sup_min=round(float(sup.mv.min()), 4), sup_max=round(float(sup.mv.max()), 4),
                unsup_min=round(float(g8[g8.near < 30].mv.min()), 4), unsup_max=round(float(g8[g8.near < 30].mv.max()), 4),
                cand_TEST_long=round(float(T[T.side > 0].cmv.mean()), 4), cand_TEST_short=round(float(T[T.side < 0].cmv.mean()), 4),
                cand_FIT_long=round(float(F[F.side > 0].cmv.mean()), 4), cand_FIT_short=round(float(F[F.side < 0].cmv.mean()), 4),
                in_sample_real_minus_cand=round(float((T.real_R.clip(LO, HI) - pred(cand, T)).mean()), 4),
                A12_support={str(w): int(sum(((T[T.cell == f"{p}|{k}"].w >= w / 1.25) & (T[T.cell == f"{p}|{k}"].w < w * 1.25)).sum() >= 30
                                             for p in PBL for k in KINDS)) for w in (35, 75, 150, 300)},
                cand_even_A12_supported=round(float(np.mean([gm(p, k, w) for p in PBL for k in KINDS for w in (35, 75, 150, 300)
                    if ((T[T.cell == f"{p}|{k}"].w >= w / 1.25) & (T[T.cell == f"{p}|{k}"].w < w * 1.25)).sum() >= 30])), 4))
R["exit_mix"] = {w: {k: round(float((x.kind == k).mean()), 3) for k in KINDS} for w, x in (("FIT", F), ("TEST", T))}
ks = T.kind.value_counts(normalize=True); km = T.groupby("kind").mv.mean()
R["rule_of_thumb_recombined_TEST"] = round(float((ks * km).sum()), 4)
fk = F.kind.value_counts(normalize=True); R["rule_of_thumb_on_FIT_kind_shares"] = round(float((fk * km).sum()), 4)

# ---------- [added] cuts the track reported ----------
A = {}
for nm, x in (("FIT", F), ("GAP", G), ("TEST", T)):
    s = x[x.kind == "stop"]; h = s.strategy.str.contains("holdtr")
    A[nm] = dict(stops=int(len(s)), mv=round(float(s.mv.mean()), 4), no_holdtr=[int((~h).sum()), round(float(s[~h].mv.mean()), 4)],
                 holdtr=[int(h.sum()), round(float(s[h].mv.mean()), 4)], ent_R=round(float(s.ent_R.mean()), 4), ext_R=round(float(s.ext_R.mean()), 4))
s = T[T.kind == "stop"]
A["halves"] = {"12-02..12-16": [int((s.date <= "2026-12-16").sum()), round(float(s[s.date <= "2026-12-16"].mv.mean()), 4)],
               "12-17..12-31": [int((s.date > "2026-12-16").sum()), round(float(s[s.date > "2026-12-16"].mv.mean()), 4)]}
R["added"] = A

# ---------- exposure: re-count from the track's own exposed.csv and from the repo ----------
e = pd.read_csv(HERE + "/../t4_backtest_move/exposed.csv"); v = e.avg_R_after_LIVE_L
R["exposed"] = dict(figures=int(len(e)), files=int(e.file.nunique()), folders=int(e.file.str.split("/").str[1].nunique()),
                    pos=int((v > 0).sum()), neg=int((v < 0).sum()),
                    pos_below={str(m): int(((v > 0) & (v < m)).sum()) for m in (0.0137, 0.0171, 0.0187, 0.0271, 0.0462)},
                    abs_below={str(m): int((v.abs() < m).sum()) for m in (0.0137, 0.0171, 0.0187, 0.0271, 0.0462)},
                    smallest_pos=sorted(v[v > 0].round(3).tolist())[:6])
json.dump(R, open(HERE + "/check.json", "w"), indent=1)
print(json.dumps(R, indent=1))

# ---------- [added by verifier, no verdict] how much the stop number leans on the moved-stop filter ----------
# Moved stops (8.9% of TEST stop exits vs 2.6% in FIT) are dropped by the cleaning. Kept in and clipped at the A1
# bounds they are a ONE-DIRECTION bound (the journal stop is the original stop, so the "slip" is the trail's gain).
r = pd.read_parquet(PACK + "/live.parquet").merge(pd.read_parquet(PACK + "/exitbars.parquet").drop_duplicates("k"), on="k", how="left")
r["kind"] = r.exit_reason.map(KMAP); r["risk"] = (r.ref_price - r.stop).abs()
m = (r.kind == "stop") & r.ref_price.notna() & r.bar_time.notna() & ~r.multi_part & (r.ref_price >= 5) & r.x_open.notna() & (r.risk > 0)
m &= ((r.entry - r.ref_price).abs() / r.ref_price <= 0.02) & ((r.x_open / r.exit - 1).abs() <= 0.10)
r = r[m].copy(); r["moved"] = r.side * (r.stop - r.exit) < -0.25 * r.risk
eng = np.where(r.side > 0, np.minimum(r.x_open, r.stop), np.maximum(r.x_open, r.stop)); q = r.shares.abs()
r["real_R"] = (r.side * (r.entry - r.ref_price) + r.side * (eng - r.exit) + r.lr8_usd / q + np.where(r.side < 0, 1.2e-4 * r.ref_price, 0)) / r.risk
r["w"] = r.risk / r.ref_price * 1e4
r["cell"] = pd.cut(r.ref_price, [5, 10, 20, 50, 100, 1e9], labels=PBL, right=False).astype(str) + "|stop"
r["mv"] = r.real_R.clip(LO, HI) - pred(FROZEN, r)
r["win"] = np.where(r.date <= "2026-11-25", "FIT", np.where(r.date <= "2026-12-01", "GAP", "TEST"))
B = {w: dict(stops_all=int(len(g)), moved=int(g.moved.sum()), moved_share=round(float(g.moved.mean()), 4),
             mv_kept_only=round(float(g[~g.moved].mv.mean()), 4), mv_moved_kept_in=round(float(g.mv.mean()), 4))
     for w, g in r.groupby("win")}
R["added_verifier_moved_stop_bound"] = B; print(json.dumps(B, indent=1))
json.dump(R, open(HERE + "/check.json", "w"), indent=1)
