"""I5 dry-run check of a SAMPLE pack (inputs only, no outcome; never a result). Educational only - not financial advice.
usage: check_sample.py DATA_DIR CODE_DIR bb [bb ...]     DATA_DIR holds sample_bars1/ (fetch_sample.py) and sample_pack/ (build_rs.py with ONLY_LAST=1 END=2026-12-24)
1. no reading or control is NaN-only; names without bars carry nothing; SPY's rows are exactly 0 in the 10 SPY readings (QQQ's in rs_qqq950) and present; categories are -1 / 0 / +1.
2. point-in-time: for each bb the pack is rebuilt with the last session's 1-min bars cut after 3-min bar bb's close; every cell of the earlier sessions and of bars <= bb of the
   last session must be identical (the 13 readings, 6 controls, the raw legs, and Hunch's own inputs). Prints cells compared, cells differing and the max abs difference."""
import json, sys, subprocess, shutil, os
from pathlib import Path
import numpy as np, pandas as pd
D = Path(sys.argv[1]); code = sys.argv[2]; P = D / "sample_pack"; m = json.load(open(P / "meta.json")); last = m["dates"][-1]; mine = m["rs_new"] + m["rs_ctl"]; raw = ["raw_x_" + k for k in m["legs"]] + ["raw_p950"]
sym = [f.stem for f in (D / "sample_bars1").glob("*.parquet")]; j = [m["symbols"].index(s) for s in sym]; res = []
# sanity of the full sample pack
for k in m["rs"] + m["rs_ctl"]:
    a = np.load(P / f"{k}.npy")[:, :, j].astype(float); assert np.isfinite(a).any(), ("NaN-only", k); res.append((k, round(float(np.isfinite(a).mean()), 3)))
print("share of cells with a value on the 40 sampled names (b = 6..126; 12-24 is a half day):", res)
miss = [k for k in m["rs"] + m["rs_ctl"] if np.isfinite(np.load(P / f"{k}.npy")[:, :, [x for x in range(200) if x not in j]]).any()]; print("readings with a value on a name without bars (must be none):", miss)
js, jq = m["symbols"].index("SPY"), m["symbols"].index("QQQ"); f = lambda a: a[np.isfinite(a)]
for k in ("rs_spy950", "rs_b950", "rs_datr950", "rs_open_spy", "rs_spy1", "rs_spy5", "rs_spy10", "rs_accel", "rs_hilo", "rs_div"):
    a = f(np.load(P / f"{k}.npy")[:, :, js].astype(float)); assert len(a) and (a == 0).all(), k
a = f(np.load(P / "rs_qqq950.npy")[:, :, jq].astype(float)); assert len(a) and (a == 0).all(); print("SPY rows: exactly 0 and present in the 10 SPY readings; QQQ rows exactly 0 in rs_qqq950; SPY finite cells per reading:", len(f(np.load(P / "rs_spy950.npy")[:, :, js].astype(float))))
for k in ("rs_qqq950", "rs_rank950", "rs_open_univ", "ctl_own950", "ctl_spy950"): a = np.load(P / f"{k}.npy")[:, :, js].astype(float); assert np.isfinite(a).any(), k
for k in m["rs_cat"]: assert set(np.unique(f(np.load(P / f"{k}.npy").astype(float)))) <= {-1., 0., 1.}
h = np.load(P / "rs_hilo.npy").astype(float); assert (f(h[:, :m["hilo_first"] - 6]) == 0).all(); r = f(np.load(P / "rs_rank950.npy").astype(float)); assert r.min() > 0 and r.max() < 1
print("categories in {-1,0,1}; rs_hilo is 0 on bars 6..8; rs_rank950 inside (0,1)")
worst = {}
for bb in [int(x) for x in sys.argv[3:]]:
    cut = pd.Timestamp(f"{last} 09:30", tz="America/New_York") + pd.Timedelta(minutes=3 * (bb + 1)); B = D / "tmp_cut_bars"; Q = D / "tmp_cut_pack"; shutil.rmtree(B, ignore_errors=True); shutil.rmtree(Q, ignore_errors=True); B.mkdir()
    for s in sym: x = pd.read_parquet(D / "sample_bars1" / f"{s}.parquet"); x[x.index < cut].to_parquet(B / f"{s}.parquet")
    subprocess.run([sys.executable, code + "/build_rs.py", str(B), str(Q), "1"], check=True, env={**os.environ, "ONLY_LAST": "1", "END": "2026-12-24"}, stdout=subprocess.DEVNULL)
    mq = json.load(open(Q / "meta.json")); assert mq["dates"] == m["dates"]
    for grp, names in (("13 readings + 6 controls", mine), ("raw legs + p950", raw), ("Hunch v1/v2 inputs (BASE)", m["base"]), ("raw price grids", ["raw_c", "raw_filled", "raw_m1c", "raw_vwap", "raw_atr"])):
        mx, nd_, n = 0.0, 0, 0
        for k in names:
            a, b = np.load(P / f"{k}.npy").astype(float), np.load(Q / f"{k}.npy").astype(float); hi = bb + 1 if k.startswith("raw_") else bb - 6 + 1
            a = np.concatenate([a[:2].ravel(), a[2, :hi].ravel()]); b = np.concatenate([b[:2].ravel(), b[2, :hi].ravel()]); ne = ~((a == b) | (np.isnan(a) & np.isnan(b))); n += a.size; nd_ += int(ne.sum())
            if ne.any(): mx = max(mx, float(np.nanmax(np.abs(np.where(ne, np.nan_to_num(a) - np.nan_to_num(b), 0))))); worst.setdefault(grp, set()).add(k)
        print(f"cut after bar {bb} ({cut.strftime('%H:%M')}): {grp}: cells compared {n}, differing {nd_}, max abs difference {mx}")
    shutil.rmtree(B); shutil.rmtree(Q)
print("grids that differed:", {k: sorted(v) for k, v in worst.items()})
