"""I14 pre-registration critic check (BEFORE scoring). Educational only - not financial advice.
Input-against-input only: no label, forward return or R is read or computed here.
  A. every own-stock reading of bblib.bb_feats is recomputed with plain Python loops from Hunch's 3-min bars (and the 1-min bars for
     the 5-min z and m1c) and compared;
  B. point in time: the 1-min data are cut after bar b's last minute, everything is rebuilt, and the reading at b must not change;
  C. bblib's bar sigma against Hunch v2's own (r0_bp / z0 from mcf.hunch.v2.micro_features);
  D. if the pack exists: stored values against a fresh bb_feats, and bb_xs20 / bb_spy20 against the stored bb_z20 grid.
usage: MCF_ROOT=/home/user/MCF python prereg_check.py [BARS1_DIR] [PACK_DIR]     (1 core)"""
import math, os, sys, warnings
from pathlib import Path
import numpy as np, pandas as pd
os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.path.insert(0, os.environ.get("MCF_ROOT", "/home/user/MCF")); sys.path.insert(0, str(Path(__file__).resolve().parent))
from mcf.hunch import data as D, v2 as V
from mcf.data.bars import close_min
from bblib import OWN, bb_feats
warnings.simplefilter("ignore")
B1 = Path(sys.argv[1] if len(sys.argv) > 1 else "/home/user/scratch/bars1"); PACK = Path(sys.argv[2] if len(sys.argv) > 2 else "/home/user/scratch/pack")
NAMES = ["AAPL", "SPY", "RWM"]                       # large, index, thin (many no-trade bars)
DAYS = ["2026-12-24", "2026-12-30", "2026-12-31"]    # a 13:00 half day + the 2 newest sessions
NSESS = 30                                           # sessions loaded (build.py warms up with 24)
nan = float("nan")


def load(s):
    x = pd.read_parquet(B1 / f"{s}.parquet").astype(float); days = sorted(set(x.index.strftime("%Y-%m-%d")))[-NSESS:]
    return x[x.index >= pd.Timestamp(days[0], tz=D.TZ)]


def panel(m):
    """one symbol's Hunch panel rows as build.py hands them to bb_feats (build_panel: own_features(bars3), float32 prices)"""
    f = D.own_features(D.bars3(m, close_min)); f["date"] = f.date.astype(str)
    for k in ("o", "h", "l", "c", "atr"): f[k] = f[k].astype(np.float32)
    return f[["date", "b", "o", "h", "l", "c", "atr", "filled"]].reset_index(drop=True)


def pstat(w):
    mu = sum(w) / len(w); return mu, math.sqrt(max(sum((x - mu) ** 2 for x in w) / len(w), 0.0))


def clip(x, a):
    return x if x != x else max(-a, min(a, x))


def loops(m, p):
    """plain-loop recomputation; returns a DataFrame aligned with p"""
    idx = m.index.tz_convert(D.TZ); mins = list(idx.hour * 60 + idx.minute - 570); dstr = list(idx.strftime("%Y-%m-%d")); mc = [float(x) for x in m.close]
    one = {}                                           # (day, minute) -> 1-min close
    for d, mi, c in zip(dstr, mins, mc):
        if 0 <= mi < close_min(d) - 570: one[(d, mi)] = c
    days = sorted(set(p.date)); rows = {d: p[p.date == d] for d in days}; out = []
    num = den = 0.0; cnt = 0; a60 = 2 / 61; dclose = []  # sigma EWM state (across days, NaN skipped), prior session closes
    for d in days:
        g = rows[d]; c = [float(x) for x in g.c]; h = [float(x) for x in g.h]; l = [float(x) for x in g.l]; atr = [float(x) for x in g.atr]; n = len(c)
        c5 = []; last = nan                            # 5-min closes from 09:30, carried forward inside the day
        for j in range((close_min(d) - 570) // 5):
            for mi in range(5 * j, 5 * j + 5):
                if (d, mi) in one: last = one[(d, mi)]
            c5.append(last)
        z20s, sd20s = [], []; en = ed = 0.0; a20 = 2 / 21; walk = 0
        for b in range(n):
            r = {}
            if b > 0:
                x = (math.log(c[b] / c[b - 1]) * 1e4) ** 2; num = num * (1 - a60) + x; den = den * (1 - a60) + 1; cnt += 1
            sig = max(math.sqrt(num / den), 1.0) if cnt >= 5 else nan; r["_sig"] = sig
            for name, nn, mp in (("bb_z20", 20, 7), ("bb_z12", 12, 7), ("bb_z60", 60, 20)):
                w = c[max(0, b - nn + 1):b + 1]; z = nan
                if len(w) >= mp:
                    mu, sd = pstat(w)
                    if sd > 1e-9: z = clip((c[b] - mu) / sd, 8)
                    if name == "bb_z20": mu20, sd20 = mu, (sd if sd > 1e-9 else nan)
                elif name == "bb_z20": mu20 = sd20 = nan
                r[name] = z
            z = r["bb_z20"]; z20s.append(z); sd20s.append(sd20)
            j = (3 * (b + 1)) // 5 - 1; z5 = nan       # number of 5-min bars fully inside the first 3(b+1) minutes, minus 1
            assert 5 * (j + 1) <= 3 * (b + 1) < 5 * (j + 2)
            if j >= 11 and all(x == x for x in c5[j - 11:j + 1]):
                mu, sd = pstat(c5[j - 11:j + 1])
                if sd > 1e-9: z5 = clip((c5[j] - mu) / sd, 8)
            r["bb_z12_5m"] = z5
            r["bb_out20"] = nan if z != z else (1.0 if z > 2 else -1.0 if z < -2 else 0.0)
            pz = z20s[b - 1] if b > 0 else nan
            r["bb_re20"] = nan if (z != z or pz != pz) else (1.0 if (pz > 2 and z <= 2) else -1.0 if (pz < -2 and z >= -2) else 0.0)
            r["bb_width20"] = 4 * sd20 / c[b] * 1e4 / sig
            ok = [x for x in sd20s if x == x]; r["bb_squeeze"] = clip(math.log(sd20 / (sum(ok) / len(ok))), 5) if sd20 == sd20 else nan
            if z != z: r["bb_wick20"] = nan
            else:
                U, L = mu20 + 2 * sd20, mu20 - 2 * sd20; up = h[b] > U and c[b] <= U; dn = l[b] < L and c[b] >= L
                r["bb_wick20"] = 1.0 if (up and not dn) else -1.0 if (dn and not up) else 0.0
            s = 0 if z != z else (1 if z > 1 else -1 if z < -1 else 0)
            walk = (walk + s) if (s != 0 and walk * s > 0) else s; r["bb_walk20"] = nan if z != z else float(walk)
            en = en * (1 - a20) + c[b]; ed = ed * (1 - a20) + 1; ema = en / ed if b + 1 >= 7 else nan
            r["kc_z20"] = clip((c[b] - ema) / atr[b], 20) if (atr[b] == atr[b] and atr[b] != 0) else nan
            r["bb_dz3"] = z - z20s[b - 3] if b >= 3 else nan
            if len(dclose) >= 19:
                mu, sd = pstat(dclose[-19:] + [c[b]]); r["bb_z20d"] = clip((c[b] - mu) / sd, 8) if sd > 1e-6 else nan
            else: r["bb_z20d"] = nan
            r["m1c"] = one.get((d, 3 * b), nan)
            out.append(r)
        dclose.append(c[-1])
    return pd.DataFrame(out)


def cmp(a, b, tol):
    a, b = np.asarray(a, float), np.asarray(b, float); both = np.isfinite(a) & np.isfinite(b); miss = int((np.isfinite(a) != np.isfinite(b)).sum())
    return int(both.sum()), miss, float(np.abs(a - b)[both].max()) if both.any() else 0.0, int((np.abs(a - b)[both] > tol).sum())


if __name__ == "__main__":
    bad = 0; M = {s: load(s) for s in NAMES}; P = {s: panel(M[s]) for s in NAMES}; FE = {}
    print("A. plain loops vs bblib.bb_feats (rows of", DAYS, "bars 0..129; n both finite, NaN mismatches, max |diff|, rows over tolerance)")
    for s in NAMES:
        p = P[s]; f = bb_feats(M[s], p, close_min, D.TZ); FE[s] = f; q = loops(M[s], p); k = p.date.isin(DAYS).to_numpy()
        print(f"  {s}: rows {int(k.sum())}, no-trade bars {int(p.filled[k].sum())}")
        for col in OWN + ["m1c"]:
            tol = 0 if col in ("bb_out20", "bb_re20", "bb_wick20", "bb_walk20", "m1c") else 2e-3 if col in ("bb_z20d", "bb_z60") else 1e-4   # float32 prices: the squared-sum form of bb_z20d and long windows lose a few digits
            n, miss, mx, over = cmp(f[col][k], q[col][k], tol); flag = "" if (miss == 0 and over == 0) else "  <-- CHECK"; bad += bool(flag)
            print(f"    {col:11s} n={n:4d} nan_mismatch={miss:3d} max_diff={mx:.2e} over={over}{flag}")
    print("C. bar sigma: bblib (via bb_width20) vs Hunch v2 (r0_bp / z0)")
    for s in NAMES:
        b3 = D.bars3(M[s], close_min); b3.insert(0, "symbol", s); b3["date"] = b3.date.astype(str); F = V.micro_features(b3, {s: M[s]}); q = loops(M[s], P[s])
        hs = (F.r0_bp / F.z0).to_numpy(float); ok = np.isfinite(hs) & (np.abs(F.r0_bp.to_numpy(float)) > 0) & P[s].date.isin(DAYS).to_numpy()
        d = np.abs(hs[ok] / q._sig.to_numpy()[ok] - 1); print(f"  {s}: n={int(ok.sum())} max relative diff {d.max():.2e}"); bad += d.max() > 1e-3
    print("B. point in time: 1-min data cut after bar b's last minute, everything rebuilt, reading at b compared with the full-data reading")
    for s in NAMES:
        p = P[s]; f = FE[s]; worst = 0.0; nm = 0; n = 0
        for d in DAYS[-2:]:
            nb = D.n_buckets(close_min(d))
            for b in list(range(6, nb, 7)) + [nb - 1]:
                cut = pd.Timestamp(d + " 09:30", tz=D.TZ) + pd.Timedelta(minutes=3 * (b + 1)); mt = M[s][M[s].index < cut]; pt = panel(mt); ft = bb_feats(mt, pt, close_min, D.TZ)
                i = np.flatnonzero((p.date == d) & (p.b == b))[0]; it = np.flatnonzero((pt.date == d) & (pt.b == b))[0]
                if p.filled[i] or not np.isfinite(p.atr[i]): continue
                a, c = f.iloc[i][OWN + ["m1c"]].to_numpy(float), ft.iloc[it][OWN + ["m1c"]].to_numpy(float); n += 1
                nm += int((np.isfinite(a) != np.isfinite(c)).sum()); k = np.isfinite(a) & np.isfinite(c); worst = max(worst, float(np.abs(a - c)[k].max()))
        print(f"  {s}: {n} cut points, NaN mismatches {nm}, max |diff| {worst:.2e}"); bad += (nm > 0) or (worst > 1e-9)
    if (PACK / "meta.json").exists():
        import json
        meta = json.load(open(PACK / "meta.json")); dates, sym, g0 = meta["dates"], meta["symbols"], meta["g0"]
        print("D. pack spot-check (stored float16 vs fresh bb_feats; bars", g0, "..126)")
        G = lambda n: np.load(PACK / f"{n}.npy", mmap_mode="r")
        for s in NAMES:
            p = P[s]; f = FE[s]; si = sym.index(s)
            for col in OWN:
                mx = 0.0; nm = 0; n = 0
                for d in DAYS:
                    di = dates.index(d); k = ((p.date == d) & (p.b >= g0) & (p.b <= 126)).to_numpy(); a = np.full(121, np.nan); a[p.b[k].to_numpy(int) - g0] = f[col][k].to_numpy(float)
                    st = np.asarray(G(col)[di, :, si], float); both = np.isfinite(a) & np.isfinite(st); nm += int((np.isfinite(a) != np.isfinite(st)).sum()); n += int(both.sum())
                    if both.any(): mx = max(mx, float((np.abs(a - st)[both] / np.maximum(1, np.abs(a[both]))).max()))
                flag = "" if (nm == 0 and mx < 5e-3) else "  <-- CHECK"; bad += bool(flag); print(f"  {s} {col:11s} n={n} nan_mismatch={nm} max_rel_diff={mx:.2e}{flag}")
        z = np.asarray(G("bb_z20"), np.float64); fl = np.asarray(np.load(PACK / "raw_filled.npy", mmap_mode="r")[:, g0:g0 + 121], float); xs = np.asarray(G("bb_xs20"), np.float64); sp = np.asarray(G("bb_spy20"), np.float64)
        for d in DAYS:
            di = dates.index(d); mx = 0.0
            for bi in range(0, 121, 10):
                v = z[di, bi]; live = (fl[di, bi] == 0) & np.isfinite(v)
                if live.sum() < 2: continue
                r = pd.Series(v[live]).rank(pct=True).to_numpy(); mx = max(mx, float(np.nanmax(np.abs(r - xs[di, bi][live]))))
            ds = np.nanmax(np.abs(sp[di] - z[di][:, [sym.index("SPY")]])) if np.isfinite(sp[di]).any() else 0.0
            print(f"  {d}: bb_xs20 vs rank of stored bb_z20 max diff {mx:.3f} (float16 ties allowed: <= 0.02); bb_spy20 vs SPY's bb_z20 max diff {ds:.2e}"); bad += (mx > 0.02) or (ds > 1e-6)
    else: print("D. pack not ready: spot-check not run")
    print("RESULT:", "all checks agree" if not bad else f"{bad} line(s) to look at")
