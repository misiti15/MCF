"""WK-10 B score: K6-ranked picks vs first-come TAKEN lots on the 59 brake events, exactly as PREREG.md (one configuration).
Usage: python score.py <scratch: pool.csv events.csv alp_daily.parquet alp_min20.parquet days.parquet> <out_dir>.
K6 = frozen MOVEHUNT_1127 logit coefficients, FIT standardisation recomputed from the 2-year minute cache (days.parquet of
../a_harness/build.py). Educational only - not financial advice."""
import json, math, sys
from pathlib import Path
import numpy as np, pandas as pd
S, OUT = Path(sys.argv[1]), Path(sys.argv[2])
FEATS = ["gap", "rvol", "rng", "mv", "idio", "pdr", "dv", "atrp"]
COEF = json.load(open("/home/user/MCF/research/movehunt_1127/results.json"))["logit_coef"]
lines = []
def p(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); lines.append(s)
def day_t(v):
    v = np.asarray(v, float); v = v[np.isfinite(v)]
    return float(v.mean() / (v.std(ddof=1) / math.sqrt(len(v)))) if len(v) > 2 and v.std() > 0 else float("nan")

def feats(x):
    x = x.copy(); x["atrp"] = x.atr / x.prev_close
    x["gap"] = (x.open / x.prev_close - 1).abs() / x.atrp; x["rvol"] = x.v20 / x.v20_med; x["rng"] = (x.h20 - x.l20) / x.atr
    x["mv"] = (x.p50 - x.open).abs() / x.atr; x["idio"] = (x.p50 / x.open - 1 - x.spy_r20).abs() / x.atrp
    x["pdr"] = x.pdr_raw / x.atr; x["dv"] = np.log(x.adv20)
    return x
def zmat(x):
    return np.column_stack([np.log1p(x[f].clip(lower=0)) if f != "dv" else x[f] for f in FEATS])

# ---- FIT standardisation from the history cache (MOVEHUNT eligibility and FIT dates)
H = pd.read_parquet(S / "days.parquet").rename(columns={"atr_mh": "atr", "adv20_mh": "adv20"})
H["open"] = H.open.where(H.first_mm == 0)
spy = H[H.symbol == "SPY"].set_index("date"); H["spy_r20"] = H.date.map(spy.p50 / spy.open - 1)
lastmax = H.groupby("date").last_mm.transform("max")
H = H[(H.p50 >= 5) & (H.adv20 >= 20e6) & H.atr.gt(0) & (H.n20 >= 15) & H.open.notna() & H.prev_close.notna() & (H.last_mm >= lastmax - 5) & H.v20_med.gt(0) & H.spy_r20.notna()]
H = feats(H); fit = H[H.date.between("2024-10-01", "2024-10-31") | H.date.between("2025-03-01", "2025-09-30")]
Zf = zmat(fit); mu, sd = Zf.mean(0), Zf.std(0); w = np.array([COEF[f] for f in FEATS])
p(f"WK-10 B | K6 FIT standardisation: {len(fit)} symbol-days, {fit.date.nunique()} sessions; coefficients {COEF}")
H["K6"] = ((zmat(H) - mu) / sd) @ w

# ---- live-window features from Alpaca bars
D = pd.read_parquet(S / "alp_daily.parquet").sort_values(["symbol", "date"]); g = D.groupby("symbol")
D["prev_close"] = g.c.shift(1); tr = np.maximum(D.h, D.prev_close) - np.minimum(D.l, D.prev_close)
D["atr"] = tr.groupby(D.symbol).transform(lambda x: x.shift(1).rolling(14, min_periods=14).mean())
D["adv20"] = (D.c * D.v).groupby(D.symbol).transform(lambda x: x.shift(1).rolling(20, min_periods=20).mean())
D["pdr_raw"] = (D.h - D.l).groupby(D.symbol).shift(1)
M = pd.read_parquet(S / "alp_min20.parquet"); ts = pd.to_datetime(M.t, utc=True).dt.tz_convert("America/New_York")
M["date"] = ts.dt.strftime("%Y-%m-%d"); M["mm"] = ts.dt.hour * 60 + ts.dt.minute - 570; M = M[(M.mm >= 0) & (M.mm < 20)].sort_values(["symbol", "date", "mm"])
m = M.groupby(["symbol", "date"]).agg(open=("o", "first"), first_mm=("mm", "first"), p50=("c", "last"), h20=("h", "max"), l20=("l", "min"), v20=("v", "sum"), n20=("mm", "size")).reset_index()
m["open"] = m.open.where(m.first_mm == 0)
m["v20_med"] = m.groupby("symbol").v20.transform(lambda x: x.shift(1).rolling(20, min_periods=15).median())
L = m.merge(D[["symbol", "date", "prev_close", "atr", "adv20", "pdr_raw"]], on=["symbol", "date"])
sp = L[L.symbol == "SPY"].set_index("date"); L["spy_r20"] = L.date.map(sp.p50 / sp.open - 1)
L = feats(L); ok = L[FEATS].notna().all(1) & np.isfinite(L[FEATS]).all(1) & L.atr.gt(0) & L.v20_med.gt(0)
L = L[ok].copy(); L["K6"] = ((zmat(L) - mu) / sd) @ w
chk = L.merge(H[["symbol", "date", "K6"]], on=["symbol", "date"], suffixes=("", "_cache"))
if len(chk):
    rc = chk.groupby("date").apply(lambda q: q.K6.rank().corr(q.K6_cache.rank()) if len(q) > 20 else np.nan).dropna()
    p(f"K6 from Alpaca bars vs from the history cache on shared symbol-days ({len(chk)} rows, {len(rc)} sessions <= 12-03): mean per-session rank correlation {rc.mean():.3f} (min {rc.min():.3f})")

# ---- pools and picks
P = pd.read_csv(S / "pool.csv").merge(L[["symbol", "date", "K6"]].rename(columns={"date": "day"}), on=["symbol", "day"], how="left")
E = pd.read_csv(S / "events.csv")
p(f"events {len(E)}; pool lots {len(P)} (taken {int((P.kind == 'taken').sum())}, skipped usable {int((P.kind == 'skipped').sum())}); K6 score present on {P.K6.notna().mean():.1%} of pool lots")
ev = []
for (acct, setup, day), q in P.groupby(["acct", "setup", "day"]):
    tk = q[q.kind == "taken"]; k = len(tk)
    if k == 0 or (q.kind == "skipped").sum() == 0:
        ev.append({"acct": acct, "setup": setup, "day": day, "k": k, "dropped": True}); continue
    pick = q.assign(_s=q.K6.fillna(-np.inf)).sort_values(["_s", "order"], ascending=[False, True]).head(k)
    ev.append({"acct": acct, "setup": setup, "day": day, "k": k, "dropped": False, "pool": len(q), "swapped": int((pick.kind == "skipped").sum()),
               "r_taken": tk.r.sum(), "r_pick": pick.r.sum(), "d": pick.r.sum() - tk.r.sum(), "d_nohc": pick.r_nohc.sum() - tk.r_nohc.sum(),
               "r_skipped_avg": q[q.kind == "skipped"].r.mean(), "r_taken_avg": tk.r.mean(),
               "rank_corr_k6_r": q.K6.rank().corr(q.r.rank()) if q.K6.notna().sum() > 5 else np.nan})
V = pd.DataFrame(ev); V.to_csv(OUT / "events_scored.csv", index=False, float_format="%.4f")
U = V[~V.dropped].copy()
tot_k, tot_d = U.k.sum(), U.d.sum(); per_lot = tot_d / tot_k
ds = U.groupby("day").agg(d=("d", "sum"), k=("k", "sum"), dn=("d_nohc", "sum")); ds["pl"] = ds.d / ds.k
t = day_t(ds.pl); best = ds.d.idxmax()
wo_best = (tot_d - ds.d[best]) / (tot_k - ds.k[best]); has1125 = "2026-11-25" in ds.index
wo_1125 = (tot_d - ds.d["2026-11-25"]) / (tot_k - ds.k["2026-11-25"]) if has1125 else per_lot
st = U.groupby("setup").agg(events=("d", "size"), k=("k", "sum"), swapped=("swapped", "sum"), d=("d", "sum")); st["per_lot"] = st.d / st.k
imp = float((st.d > 0).mean())
p(f"\nscored events {len(U)} of {len(V)} (dropped {int(V.dropped.sum())}); sessions {len(ds)}; setups {len(st)}; lots kept {int(tot_k)}; picks that differ from TAKEN {int(U.swapped.sum())} ({U.swapped.sum() / tot_k:.1%})")
p(f"TAKEN (first-come) avg R/lot, Live LR8: {U.r_taken.sum() / tot_k:+.4f};  K6 picks avg R/lot (Live LR8 for taken, corrected what-if for skipped): {U.r_pick.sum() / tot_k:+.4f}")
c1, c2, c3, c4 = per_lot >= 0.03, t >= 2, (wo_best > 0) and (wo_1125 > 0), imp >= 0.60
p(f"1. per-lot improvement {per_lot:+.4f}R (need >= +0.03)  -> {'MET' if c1 else 'NOT MET'}   [total {tot_d:+.1f}R over {int(tot_k)} lots; haircut-off sensitivity {U.d_nohc.sum() / tot_k:+.4f}R, not scored]")
p(f"2. day-clustered t {t:.2f} (need >= 2; {len(ds)} sessions, mean per-session per-lot diff {ds.pl.mean():+.4f})  -> {'MET' if c2 else 'NOT MET'}")
p(f"3. without the best session ({best}, {ds.d[best]:+.1f}R): {wo_best:+.4f}R; without 2026-11-25 ({(ds.d['2026-11-25'] if has1125 else 0):+.1f}R, {int(ds.k['2026-11-25']) if has1125 else 0} lots): {wo_1125:+.4f}R  -> {'MET' if c3 else 'NOT MET'}")
p(f"4. setups improved: {int((st.d > 0).sum())} of {len(st)} = {imp:.0%} (need >= 60%)  -> {'MET' if c4 else 'NOT MET'}   [worse {int((st.d < 0).sum())}, unchanged {int((st.d == 0).sum())}]")
verdict = "PASS" if (c1 and c2 and c3 and c4) else "FAIL"
p(f"VERDICT: {verdict}   (configurations: 1)")
p(f"\nwithin-pool rank correlation of K6 with lot R (per event, mean): {U.rank_corr_k6_r.mean():+.3f}; events with d > 0: {int((U.d > 0).sum())}, < 0: {int((U.d < 0).sum())}, = 0: {int((U.d == 0).sum())}")
p(f"skipped lots avg R (corrected) {P[P.kind == 'skipped'].r.mean():+.4f} vs taken {P[P.kind == 'taken'].r.mean():+.4f} (all pool lots)")
p("\nper session:"); p(ds.assign(per_lot=ds.pl)[["k", "d", "per_lot"]].round(3).to_string())
p("\nper setup:"); p(st.sort_values("d").round(3).to_string())
ac = U.groupby("acct").agg(events=("d", "size"), k=("k", "sum"), swapped=("swapped", "sum"), d=("d", "sum")); ac["per_lot"] = ac.d / ac.k
p("\nper account:"); p(ac.round(3).to_string())
q = U[(U.acct == "testingd") & (U.day == "2026-11-25") & U.setup.str.startswith("GEN-261027-10")]
if len(q):
    r = q.iloc[0]; p(f"\nTesting D 11-25 GEN-261027-10 case: k {int(r.k)}, pool {int(r['pool'])}, swapped {int(r.swapped)}, taken {r.r_taken:+.1f}R, K6 picks {r.r_pick:+.1f}R, d {r.d:+.1f}R; skipped avg {r.r_skipped_avg:+.3f} vs taken avg {r.r_taken_avg:+.3f}")
p("Educational only - not financial advice.")
json.dump({"events": int(len(V)), "scored": int(len(U)), "sessions": int(len(ds)), "setups": int(len(st)), "lots": int(tot_k), "swapped": int(U.swapped.sum()),
           "per_lot": round(float(per_lot), 4), "per_lot_haircut_off": round(float(U.d_nohc.sum() / tot_k), 4), "day_t": round(t, 2), "wo_best": round(float(wo_best), 4),
           "best_session": best, "wo_1125": round(float(wo_1125), 4), "setups_improved": round(imp, 3), "bars": [bool(c1), bool(c2), bool(c3), bool(c4)], "verdict": verdict, "configs": 1},
          open(OUT / "results.json", "w"), indent=1)
(OUT / "score_out.txt").write_text("\n".join(lines) + "\n")
