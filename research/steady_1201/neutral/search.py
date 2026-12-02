"""FIT-only greedy multi-indicator search (internal walk-forward: select on FIT-A = 2024-10 + 2025-03..06, read FIT-B =
2025-07..09). Net R under LIVE-L (both legs). Every (filter set x exit variant) evaluated is counted in out/search_count.json.
Educational only - not financial advice."""
import sys, os, json, itertools
import numpy as np, pandas as pd
from numba import njit
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import evlib as V

HERE = os.path.dirname(os.path.abspath(__file__))


@njit(cache=True)
def evalc(order, sym, day, t, x, net, mask, half, ndays):
    """One position per stock at a time (order = sorted by stock, day, t). Returns per-day sums for halves A/B + counts."""
    ds = np.zeros(ndays); dn = np.zeros(ndays, np.int64)
    ls = -1; ld = -1; lx = -1
    for j in range(len(order)):
        i = order[j]
        if not mask[i]:
            continue
        if sym[i] != ls or day[i] != ld:
            ls = sym[i]; ld = day[i]; lx = -1
        if t[i] + 1 >= lx:
            lx = x[i]; ds[day[i]] += net[i]; dn[day[i]] += 1
    return ds, dn


def stats(ds, dn, dayhalf, h):
    m = (dayhalf == h) & (dn > 0)
    n = dn[m].sum()
    if m.sum() < 20 or n < 60:
        return None
    s = ds[m]
    return dict(n=int(n), days=int(m.sum()), r=float(s.sum() / n), t=float(s.mean() / (s.std() / np.sqrt(len(s)) + 1e-12)),
                gd=float((s > 0).mean()), tpd=float(n / m.sum()))


def prims(F, fam):
    """Boolean filter primitives by dimension (side-relative where it matters: s = sign of the residual move)."""
    s = np.sign(F.zo if fam == "fx" else F.z).values
    D = {}
    if fam == "fx":
        D["gap"] = {"gap_al": s * F.zg.values > 0.3, "gap_op": s * F.zg.values < -0.3, "gap_q": np.abs(F.zg.values) < 0.3}
        D["z30"] = {"z30_al": s * F.z30.values > 0.5, "z30_op": s * F.z30.values < -0.5, "z30_q": np.abs(F.z30.values) < 0.5}
        D["vr"] = {"vr12": F.vr.values >= 1.2, "vr2": F.vr.values >= 2.0, "vrlo": F.vr.values < 1.0}
    else:
        x = np.where(s > 0, F.rsi.values, 100 - F.rsi.values)
        D["rsi"] = {"rsi80": x >= 80, "rsi70": x >= 70, "rsilo": x < 70}
        D["gap"] = {"gap_al": s * F.gap_u.values > 0.3, "gap_op": s * F.gap_u.values < -0.3, "gap_q": np.abs(F.gap_u.values) < 0.3}
        D["vr"] = {"vr15": F.vr.values >= 1.5, "vr3": F.vr.values >= 3.0, "vrlo": F.vr.values < 1.0}
    D["etf"] = {"etf_al": s * F.etf_z.values > 0.5, "etf_op": s * F.etf_z.values < -0.5, "etf_q": np.abs(F.etf_z.values) < 0.5}
    D["spy"] = {"spy_al": s * F.spy_ret_bps.values > 10, "spy_op": s * F.spy_ret_bps.values < -10, "spy_q": np.abs(F.spy_ret_bps.values) <= 10}
    D["rv"] = {"rvlo": F.rvpct.values < 0.5, "rvhi": F.rvpct.values >= 0.5}
    D["grp"] = {"grpA": F.grp.values == "A", "grpB": F.grp.values == "B"}
    D["brd"] = {"brd_al": s * (F.breadth.values - 0.5) > 0.1, "brd_op": s * (F.breadth.values - 0.5) < -0.1}
    D["r2"] = {"r2hi": F.r2.values >= 0.4, "r2lo": F.r2.values < 0.4}
    return D


def bases(F, fam):
    t = F.t.values
    if fam == "fx":
        az = np.abs(F.zo.values)
        tsets = {"t945": t == 14, "t1000": t == 29, "t1030": t == 59, "t11_1130": (t == 89) | (t == 119),
                 "t1230_1330": (t == 179) | (t == 239), "t1430": t == 299, "t_am": t <= 119, "t_all": t >= 0}
        for th in (1.0, 1.5, 2.0, 2.5, 3.0):
            for tn, tm in tsets.items():
                yield f"zo>={th}|{tn}", (az >= th) & tm
    else:
        tsets = {"t<1030": t < 60, "t1030_1400": (t >= 60) & (t < 270), "t>=1400": t >= 270, "t_all": t >= 0}
        for L in (15, 30, 60, 0):
            for Z in (2.5, 3.5):
                for tn, tm in tsets.items():
                    yield f"L{L}Z{Z}|{tn}", (F.L.values == L) & (F.Z.values == Z) & tm


def run(fam, maxf=6, min_n=120):
    F = V.load(("FIT",), fam=fam)
    VA = V.variants(fam); KS = V.FAM[fam][0]
    CM = V.cost_matrix(F, fam=fam)
    days = np.array(sorted(F.date.unique())); day = np.searchsorted(days, F.date.values)
    dayhalf = np.where(days < "2025-07-01", 0, 1)
    sym = pd.factorize(F.sym)[0]; t = F.t.values.astype(np.int64)
    order = np.lexsort((t, day, sym)).astype(np.int64)
    P = prims(F, fam)
    NET = {v: ((F[f"g{v}"].values - CM[:, v]) / (KS[k[1]] * F.u_bps.values)).astype(np.float64) for v, k in enumerate(VA)}
    XX = {v: F[f"x{v}"].values.astype(np.int64) for v in range(len(VA))}
    count = 0; res = []
    for bname, bm in bases(F, fam):
        for v, key in enumerate(VA):
            cur = bm.copy(); names = []; used = set()
            ds, dn = evalc(order, sym, day, t, XX[v], NET[v], cur, dayhalf, len(days)); count += 1
            sa = stats(ds, dn, dayhalf, 0)
            if sa is None:
                continue
            sb = stats(ds, dn, dayhalf, 1)
            res.append(dict(fam=fam, base=bname, var=key, filt="", A=sa, B=sb))
            best_t = sa["t"]
            for step in range(maxf):
                cand = None
                for dim, opts in P.items():
                    if dim in used:
                        continue
                    for on, om in opts.items():
                        m = cur & om
                        ds, dn = evalc(order, sym, day, t, XX[v], NET[v], m, dayhalf, len(days)); count += 1
                        a = stats(ds, dn, dayhalf, 0)
                        if a is None or a["n"] < min_n:
                            continue
                        if cand is None or a["t"] > cand[0]["t"]:
                            cand = (a, dim, on, m, ds, dn)
                if cand is None or cand[0]["t"] <= best_t:
                    break
                a, dim, on, m, ds, dn = cand
                best_t = a["t"]; cur = m; used.add(dim); names.append(on)
                res.append(dict(fam=fam, base=bname, var=key, filt="+".join(names), A=a, B=stats(ds, dn, dayhalf, 1)))
    return res, count


if __name__ == "__main__":
    fam = sys.argv[1]
    res, count = run(fam)
    R = pd.json_normalize(res)
    R["var"] = R["var"].astype(str)
    R.to_parquet(f"{V.N.ND}/search_{fam}.parquet", index=False)
    json.dump(dict(fam=fam, configs=count), open(f"{HERE}/out/search_count_{fam}.json", "w"))
    print(fam, "configs evaluated", count, "rows", len(R))
    cols = ["base", "var", "filt", "A.n", "A.r", "A.t", "A.gd", "B.n", "B.r", "B.t", "B.gd"]
    print(R.sort_values("A.t", ascending=False)[cols].head(20).round(3).to_string())
    R["mint"] = np.minimum(R["A.t"], R["B.t"])
    print(R.sort_values("mint", ascending=False)[cols].head(20).round(3).to_string())
