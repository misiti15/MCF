"""FIT-only exhaustive search: base (threshold x time window) x exit variant x up to 3 extra filters from 10 dimensions.
Selection on FIT-A, read on FIT-B (internal walk-forward). LIVE-L net R, one position per stock. All evaluations counted.
Educational only - not financial advice."""
import sys, os, json, itertools, time
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import evlib as V
from search import evalc, prims, bases, HERE


def st(ds, dn, m):
    m = m & (dn > 0); n = dn[m].sum(); s = ds[m]
    if len(s) < 15:
        return (n, np.nan, np.nan, np.nan)
    return (n, s.sum() / max(n, 1), s.mean() / (s.std() / np.sqrt(len(s)) + 1e-12), (s > 0).mean())


def run(fam, maxj=3):
    F = V.load(("FIT",), fam=fam)
    VA = V.variants(fam); KS = V.FAM[fam][0]
    CM = V.cost_matrix(F, fam=fam)
    days = np.array(sorted(F.date.unique())); day = np.searchsorted(days, F.date.values).astype(np.int64)
    hA = days < "2025-07-01"; hB = ~hA
    sym = pd.factorize(F.sym)[0].astype(np.int64); t = F.t.values.astype(np.int64)
    order = np.lexsort((t, day, sym)).astype(np.int64)
    P = prims(F, fam); dims = list(P)
    NET = [((F[f"g{v}"].values - CM[:, v]) / (KS[k[1]] * F.u_bps.values)).astype(np.float64) for v, k in enumerate(VA)]
    XX = [F[f"x{v}"].values.astype(np.int64) for v in range(len(VA))]
    combos = [()]
    for j in range(1, maxj + 1):
        for ds_ in itertools.combinations(dims, j):
            for opts in itertools.product(*[list(P[d]) for d in ds_]):
                combos.append(tuple(zip(ds_, opts)))
    print(fam, "filter combos", len(combos), flush=True)
    count = 0; keep = []; t0 = time.time()
    for bname, bm in bases(F, fam):
        if bm.sum() < 100:
            continue
        for c in combos:
            m = bm.copy()
            for d, o in c:
                m &= P[d][o]
            if m.sum() < 100:
                count += len(VA); continue
            for v in range(len(VA)):
                ds, dn = evalc(order, sym, day, t, XX[v], NET[v], m, hA, len(days)); count += 1
                a = st(ds, dn, hA)
                if not (a[0] >= 100 and a[2] > 1.0):
                    continue
                b = st(ds, dn, hB)
                keep.append((fam, bname, str(VA[v]), "+".join(o for _, o in c), *a, *b))
        print(bname, count, len(keep), round(time.time() - t0), flush=True)
    R = pd.DataFrame(keep, columns=["fam", "base", "var", "filt", "nA", "rA", "tA", "gdA", "nB", "rB", "tB", "gdB"])
    R.to_parquet(f"{V.N.ND}/search2_{fam}.parquet", index=False)
    json.dump(dict(fam=fam, configs=count), open(f"{HERE}/out/search2_count_{fam}.json", "w"))
    print(fam, "configs evaluated", count, "kept (tA>1)", len(R))


if __name__ == "__main__":
    run(sys.argv[1])
