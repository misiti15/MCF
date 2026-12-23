"""B1 Part 1b, step 1: draw + score fresh random generator shorts. Educational only - not financial advice.

Arms (fixed before any score was seen):
  main  seeds 2026122351..56 x 3,000 specs (PREREG); every short is scored. The verdict uses ONLY this arm.
  supp  seeds 2026122401..22 x 3,000 specs (22 = the pool's own batch count), up-context shorts only. NOT in the PREREG:
        used only to get enough tier-1 passers for the "6 of 28" null, never for the Part 1b verdict.
Per spec: per-day sums of LR8 R, n, panel-basis R and the same-minute random short (same exit, same adv floor), plus a
luck null for up-context specs (every trade replaced by a random stock at the same date+minute, same exit and floor).
Groups pooled inside the worker for the deduplicated test (main arm): SEL = FIT up-day avg > 0 with >= 30 FIT and >= 15
VALID up-day trades; REST = same counts, FIT up-day avg <= 0; SELX = SEL re-selected without 2025-04-07.
Dedup, fixed now: PRIMARY = one entry per symbol-day, R = mean over the group's entries on it; SECONDARY = earliest bar.
Usage: p1b_score.py main|supp
"""
import os, sys, time, pickle
from multiprocessing import get_context
from types import SimpleNamespace
sys.path[:0] = ["/home/user/MCF", os.path.dirname(os.path.abspath(__file__))]
import numpy as np, pandas as pd
from common import Panel, STOP
from mcf.research.generator import screen as SC
from mcf.research.generator.spec import CONTEXT, WINDOWS, GEOMS, ADV_FLOORS

T = os.environ["B1_TMP"]; POOL = os.environ["B1_POOL"]
SEEDS = {"main": range(2026122351, 2026122357), "supp": range(2026122401, 2026122423)}
P = Panel(); ND = P.n_days
DT = np.array([{"down": 0, "flat": 1, "up": 2}[x] for x in P.daytype], np.int8)
dsplit = np.array([d >= "2026-01-01" for d in P.days]).astype(np.int8)
UPF, UPV = (DT == 2) & (dsplit == 0), (DT == 2) & (dsplit == 1)
X = int(np.flatnonzero(P.days == "2025-04-07")[0])
G = {}


def bar(tod):
    t = np.asarray(tod, np.int32); return ((t // 100) * 60 + t % 100 - 590) // 5


def draw(arm):
    seen = set(pd.read_csv(POOL).spec_key); out = []; meta = []
    shim = SimpleNamespace(a=P.a, split=np.asarray(P.split))
    for sd in SEEDS[arm]:
        q = SC.quantile_table(shim, seed=sd)
        sp, rej = SC.generate(q, 3000, sd, seen, set())
        seen |= {s.key() for s in sp}; meta.append((sd, len(sp), sum(s.side == "short" for s in sp), rej))
        out += [(sd, s) for s in sp if s.side == "short"]
    return out, meta


def prep():
    """slot = day*63+bar; order = rows sorted by slot then adv desc, so rows above a floor are a prefix of the slot."""
    f = f"{T}/slots.npz"
    if not os.path.exists(f):
        slot = np.asarray(P.day, np.int32) * 63 + bar(P.a["tod"]); adv = np.asarray(P.a["adv20"])
        o = np.lexsort((-adv, slot)).astype(np.int32); ns = ND * 63
        cnt = {str(int(a)): np.bincount(slot[adv >= a], minlength=ns).astype(np.int32) for a in ADV_FLOORS}
        ctl = {}
        for g in GEOMS:
            r = P.r(g, slice(None)); ok = np.isfinite(r)
            for a in ADV_FLOORS:
                m = ok & (adv >= a); n = np.bincount(slot[m], minlength=ns)
                with np.errstate(all="ignore"): ctl[f"c_{g}_{int(a)}"] = np.bincount(slot[m], r[m], minlength=ns) / n
        np.savez(f, start=np.r_[0, np.cumsum(np.bincount(slot, minlength=ns))].astype(np.int32), order=o, **{"n_" + k: v for k, v in cnt.items()}, **ctl)
    G.update({k: v for k, v in np.load(f).items()})


def isup(s):
    return next(c for c in s.conds if c[0] in CONTEXT)[1] == ">"


def task(a):
    win, specs, arm = a                                   # specs: list of (id, Spec)
    rng = np.random.default_rng([77, list(WINDOWS).index(win), specs[0][0]])
    lo, hi = WINDOWS[win]; tod = P.a["tod"]
    rows = np.flatnonzero((np.asarray(tod) >= lo) & (np.asarray(tod) <= hi)).astype(np.int32)
    need = {}
    for _, s in specs:
        for c in s.conds: need.setdefault(c[0], set()).add((c[1], c[2]))
    M = {}
    for k, cs in need.items():
        v = P.a[k][rows]; v = v if k in CONTEXT else v.astype(np.float32)
        for op, x in cs:
            M[(k, op, x)] = np.packbits(SC._cmp(v, op, np.float16(x) if k in CONTEXT else np.float32(np.float16(x))))
    adv = P.a["adv20"][rows]
    A = {f: np.packbits(adv >= f) for f in ADV_FLOORS}; del adv, v
    sdw = P.sd[rows]; nsd = int(P.sd[-1]) + 1
    grp = {}
    def acc(name, sd, row, r, x):
        g = grp.setdefault(name, dict(s=np.zeros(nsd), x=np.zeros(nsd), c=np.zeros(nsd, np.int32), fr=np.full(nsd, 2**31 - 1, np.int32), fs=np.zeros(nsd), fc=np.zeros(nsd, np.int32)))
        g["s"][sd] += r; g["x"][sd] += x; g["c"][sd] += 1
        e = row < g["fr"][sd]; g["fs"][sd[e]] = 0; g["fc"][sd[e]] = 0; g["fr"][sd[e]] = row[e]
        e = row == g["fr"][sd]; g["fs"][sd[e]] += r[e]; g["fc"][sd[e]] += 1
    out = []
    for i, s in specs:
        m = A[s.min_adv].copy()
        for c in s.conds: m &= M[(c[0], c[1], c[2])]
        j = np.flatnonzero(np.unpackbits(m, count=len(rows)))
        if len(j):
            q = sdw[j]; j = j[np.r_[True, q[1:] != q[:-1]]]
        idx = rows[j]
        raw = np.asarray(P.a[f"r_short_{s.geom}"][idx], np.float64); ok = np.isfinite(raw); idx, raw = idx[ok], raw[ok]
        r = raw - (1.4 + 3.0 * (raw <= -STOP[s.geom])) / (0.25 * P.a["atr_d_pct"][idx].astype(np.float64) * 100)
        d = P.day[idx]; sl = d.astype(np.int64) * 63 + bar(tod[idx]); f = int(s.min_adv)
        ctl = G[f"c_{s.geom}_{f}"][sl]
        bc = lambda w=None: np.bincount(d, w, minlength=ND)
        N = bc(); S = bc(r); up = isup(s)
        res = dict(id=i, N=N.astype(np.int32), S=S.astype(np.float32), Sp=bc(raw).astype(np.float32), C=bc(ctl).astype(np.float32), Z=None)
        if up and 0 < len(idx) <= 42 * ND:
            rr = G["order"][G["start"][sl] + (rng.random(len(idx)) * G[f"n_{f}"][sl]).astype(np.int64)]
            z = np.asarray(P.a[f"r_short_{s.geom}"][rr], np.float64)
            z = np.where(np.isfinite(z), z, ctl)
            res["Z"] = bc(z).astype(np.float32); res["Zl"] = bc(z - (1.4 + 3.0 * (z <= -STOP[s.geom])) / (0.25 * P.a["atr_d_pct"][rr].astype(np.float64) * 100)).astype(np.float32)
        out.append(res)
        if arm == "main" and N[UPF].sum() >= 30 and N[UPV].sum() >= 15:
            u = DT[d] == 2; sd = P.sd[idx][u]; a4 = (sd, idx[u].astype(np.int32), r[u], r[u] - ctl[u]); t = "up" if up else "oth"
            acc(f"{t}_SEL" if S[UPF].sum() > 0 else f"{t}_REST", *a4)
            if S[UPF].sum() - S[X] > 0 and N[UPF].sum() - N[X] >= 30: acc(f"{t}_SELX", *a4)
    return win, out, {k: {kk: (vv[v["c"] > 0]) for kk, vv in v.items()} | {"sd": np.flatnonzero(v["c"])} for k, v in grp.items()}


if __name__ == "__main__":
    arm = sys.argv[1]; t0 = time.time()
    specs, meta = draw(arm); print("drawn", len(specs), meta, f"{time.time()-t0:.0f}s", flush=True)
    if arm == "supp": specs = [x for x in specs if isup(x[1])]
    prep(); print("prep", f"{time.time()-t0:.0f}s", flush=True)
    tasks = []
    ss = sorted({x[0] for x in specs}); blocks = [ss[i:i + 6] for i in range(0, len(ss), 6)]
    for b in blocks:
        for w in WINDOWS:
            q = [(i, s) for i, (sd, s) in enumerate(specs) if s.window == w and sd in b]
            tasks.append((w, q, arm))
    res, grps = [], []
    with get_context("fork").Pool(2, maxtasksperchild=1) as pool:
        for w, o, g in pool.imap_unordered(task, tasks, chunksize=1):
            res += o; grps.append(g); print(w, len(res), f"{time.time()-t0:.0f}s", flush=True)
    res.sort(key=lambda x: x["id"]); z0 = np.zeros(ND, np.float32)
    np.savez(f"{T}/{arm}.npz", N=np.stack([x["N"] for x in res]), S=np.stack([x["S"] for x in res]), Sp=np.stack([x["Sp"] for x in res]), C=np.stack([x["C"] for x in res]),
             Z=np.stack([z0 if x["Z"] is None else x["Z"] for x in res]), Zl=np.stack([z0 if x["Z"] is None else x["Zl"] for x in res]), hasZ=np.array([x["Z"] is not None for x in res]))
    pickle.dump({"specs": [(sd, s.canon(), s.key(), s.family()) for sd, s in specs], "meta": meta, "groups": grps}, open(f"{T}/{arm}.pkl", "wb"))
    print("done", f"{time.time()-t0:.0f}s")
