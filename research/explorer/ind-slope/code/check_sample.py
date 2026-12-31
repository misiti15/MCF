"""I9 dry-run check of a SAMPLE pack (inputs only; NO outcome label is built, read or correlated here; never a result). Educational only - not financial advice.
usage: check_sample.py DATA_DIR CODE_DIR [bb ...]     DATA_DIR holds sample_bars1/ (fetch_sample.py) and sample_pack/ (build_slope.py DATA_DIR/sample_bars1 DATA_DIR/sample_pack)
Rows = cells of the sampled names with a traded bar b (raw_filled = 0) and an ATR, b = 6..126: the rows Hunch guesses on (the next bar is not looked at).
1. coverage (share of those rows with a value), percentiles, distinct values; nothing constant; names without bars carry nothing; categories are -1 / 0 / +1.
2. near-duplicates: for each reading / control the largest |Pearson| and |Spearman| against the other readings, the control and every Hunch v1 / v2 input (BASE). Flag at 0.98.
3. warm-up: the last 3 sessions rebuilt with ONLY_LAST=1 (24 warm-up sessions instead of up to 31) must give the same cells (largest gap printed).
4. point in time: for each bb the last session's 1-min bars are cut after 3-min bar bb's close and the pack rebuilt; every cell of the earlier sessions and of bars <= bb
   of the last session must be identical. Hunch's own inputs are compared too and reported (they are Hunch's code, not this build's).
FULL PACK (after the bulk pull, still inputs only): env PACK_NAME / BARS_NAME name the two folders inside DATA_DIR (defaults sample_pack / sample_bars1), e.g.
PACK_NAME=pack_slope BARS_NAME=bars1. Parts 1-2 then run on at most MAXROWS rows (default 1,000,000, drawn with seed 0; said in the output) so the 117 columns fit in memory,
and the cut-off rebuilds copy only the last 30 sessions of 1-min bars. Tables go to DATA_DIR/<PACK_NAME>_coverage.csv and _neardup.csv."""
import json, sys, subprocess, shutil, os
from pathlib import Path
import numpy as np, pandas as pd
D = Path(sys.argv[1]); code = sys.argv[2]; PN, BN = os.environ.get("PACK_NAME", "sample_pack"), os.environ.get("BARS_NAME", "sample_bars1"); P = D / PN; m = json.load(open(P / "meta.json")); last = m["dates"][-1]; g0 = m["g0"]; mine = m["sl_new"] + m["sl_ctl"]; allr = m["sl"] + m["sl_ctl"]
sym = sorted(f.stem for f in (D / BN).glob("*.parquet")); j = [m["symbols"].index(s) for s in sym]; L = lambda k: np.load(P / f"{k}.npy")
rows = ((L("raw_filled")[:, g0:g0 + 121] == 0) & np.isfinite(L("raw_atr")[:, g0:g0 + 121]))[:, :, j]; n = int(rows.sum()); print(f"sample pack: {len(m['dates'])} sessions {m['dates'][0]}..{last}, {len(sym)} names with bars, {n} rows (traded bar + ATR, b = 6..126)")
MAXROWS = int(os.environ.get("MAXROWS", "1000000")); n_all = n; rows_i = np.flatnonzero(rows.ravel())
if n > MAXROWS: rows_i = np.sort(np.random.default_rng(0).choice(rows_i, MAXROWS, replace=False)); n = MAXROWS; print(f"parts 1-2 on a random {MAXROWS} of the {n_all} rows (seed 0; inputs only)")
G = {k: np.ascontiguousarray(L(k)[:, :, j]).ravel()[rows_i].astype(np.float64) for k in dict.fromkeys(allr + m["base"])}
# 1
t = []
for k in allr:
    x = G[k]; v = x[np.isfinite(x)]; q = np.quantile(v, [0.01, 0.05, 0.25, 0.5, 0.75, 0.95, 0.99]); clip = m["clip"].get(k)
    t.append(dict(reading=k, coverage=round(len(v) / n, 4), p1=q[0], p5=q[1], p25=q[2], p50=q[3], p75=q[4], p95=q[5], p99=q[6], min=v.min(), max=v.max(), sd=v.std(), distinct=len(np.unique(v)),
                  at_clip=round(float((np.abs(v) >= clip).mean()), 5) if clip else np.nan, zero=round(float((v == 0).mean()), 4)))
T = pd.DataFrame(t).set_index("reading"); pd.set_option("display.width", 250); pd.set_option("display.float_format", lambda x: f"{x:.4g}"); print(T.to_string())
assert (T.sd > 0).all() and (T.distinct > 1).all(), "a constant reading"; print("constant readings: none")
other = [x for x in range(len(m["symbols"])) if x not in j]; print("readings with a value on a name without bars (must be none):", [k for k in allr if np.isfinite(L(k)[:, :, other]).any()])
for k in m["sl_cat"]: v = G[k][np.isfinite(G[k])]; assert set(np.unique(v)) <= {-1., 0., 1.}; print(k, "shares of -1 / 0 / +1:", [round(float((v == c).mean()), 4) for c in (-1, 0, 1)])
print("coverage by bar (share of rows with a value) at b = 6, 7, 8, 9, 20, 126:"); print(pd.DataFrame({k: [np.isfinite(L(k)[:, b - g0, j][rows[:, b - g0]]).mean() for b in (6, 7, 8, 9, 20, 126)] for k in mine}, index=[6, 7, 8, 9, 20, 126]).round(3).T.to_string())
# 2
F = pd.DataFrame(G); cp = F.corr(method="pearson", min_periods=1000); cs = F.rank().corr(method="pearson", min_periods=1000); out = []
for k in allr:
    a, b = cp[k].drop(k).abs(), cs[k].drop(k).abs(); out.append(dict(reading=k, top_pearson=a.idxmax(), pearson=cp[k][a.idxmax()], top_spearman=b.idxmax(), spearman=cs[k][b.idxmax()],
                                                                     second_pearson=a.drop(a.idxmax()).idxmax(), pearson2=cp[k][a.drop(a.idxmax()).idxmax()], flag="NEAR-DUPLICATE" if max(a.max(), b.max()) > 0.98 else ""))
print("\nlargest correlation of each reading with any other reading, the control or a Hunch input (inputs only, no outcome):"); print(pd.DataFrame(out).set_index("reading").to_string())
print("\nPearson among the 15 readings + control:"); print(cp.loc[allr, allr].round(2).to_string())
T.to_csv(D / f"{PN.replace('_pack', '')}_coverage.csv"); pd.DataFrame(out).to_csv(D / f"{PN.replace('_pack', '')}_neardup.csv", index=False)
# 3, 4
env = {**os.environ, "ONLY_LAST": "1", "END": last}; A = D / "tmp_last3_pack"; shutil.rmtree(A, ignore_errors=True)
subprocess.run([sys.executable, code + "/build_slope.py", str(D / BN), str(A), "1"], check=True, env=env, stdout=subprocess.DEVNULL); ma = json.load(open(A / "meta.json")); assert ma["dates"] == m["dates"][-3:]
w = {}
for k in mine + m["base"]:
    a, b = np.load(A / f"{k}.npy").astype(float), L(k)[-3:].astype(float); ne = ~((a == b) | (np.isnan(a) & np.isnan(b)))
    if ne.any(): w[k] = (int(ne.sum()), float(np.nanmax(np.abs(np.where(ne, np.nan_to_num(a) - np.nan_to_num(b), 0)))), int((ne & (np.isnan(a) ^ np.isnan(b))).sum()))
print("\nwarm-up check, last 3 sessions built with 24 warm-up sessions against the sample pack (more warm-up): grids with a differing cell (cells, largest gap, one side missing):", w or "none")
worst = {}
for bb in [int(x) for x in sys.argv[3:]]:
    cut = pd.Timestamp(f"{last} 09:30", tz="America/New_York") + pd.Timedelta(minutes=3 * (bb + 1)); B = D / "tmp_cut_bars"; Q = D / "tmp_cut_pack"; shutil.rmtree(B, ignore_errors=True); shutil.rmtree(Q, ignore_errors=True); B.mkdir()
    lo30 = pd.Timestamp(sorted(set(pd.read_parquet(D / BN / "SPY.parquet", columns=["close"]).index.strftime("%Y-%m-%d")))[-30:][0], tz="America/New_York")   # ONLY_LAST uses the last 27 sessions; 30 are copied
    for s in sym: x = pd.read_parquet(D / BN / f"{s}.parquet", filters=[("t", ">=", lo30)]); x[x.index < cut].to_parquet(B / f"{s}.parquet")
    subprocess.run([sys.executable, code + "/build_slope.py", str(B), str(Q), "1"], check=True, env=env, stdout=subprocess.DEVNULL); assert json.load(open(Q / "meta.json"))["dates"] == ma["dates"]
    for grp, names in (("13 new readings + control", mine), ("raw_p950", ["raw_p950"]), ("Hunch v1/v2 inputs (BASE)", m["base"]), ("raw price grids", ["raw_c", "raw_filled", "raw_m1c", "raw_vwap", "raw_atr"])):
        mx, nd_, nn = 0.0, 0, 0
        for k in names:
            a, b = np.load(A / f"{k}.npy").astype(float), np.load(Q / f"{k}.npy").astype(float); hi = bb + 1 if k.startswith("raw_") else bb - g0 + 1
            a = np.concatenate([a[:2].ravel(), a[2, :hi].ravel()]); b = np.concatenate([b[:2].ravel(), b[2, :hi].ravel()]); ne = ~((a == b) | (np.isnan(a) & np.isnan(b))); nn += a.size; nd_ += int(ne.sum())
            if ne.any(): mx = max(mx, float(np.nanmax(np.abs(np.where(ne, np.nan_to_num(a) - np.nan_to_num(b), 0))))); worst.setdefault(grp, set()).add(k)
        print(f"cut after bar {bb} ({cut.strftime('%H:%M')}): {grp}: cells compared {nn}, differing {nd_}, max abs difference {mx}")
    shutil.rmtree(B); shutil.rmtree(Q)
shutil.rmtree(A); print("grids that differed after a cut:", {k: sorted(v) for k, v in worst.items()} or "none")
