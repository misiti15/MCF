"""deflatedscreen compute, month-streaming (memory-light; the full panel was OOM-killed twice in the shared cgroup).
Pass A: build the 11 train months once, keep a uniform ~400k-row sample of the generator indicators -> one qtab
        (approximates the run's own 400k-sample qtab; thresholds are 2-s.f. rounded by spec.nice, and the spec RNG stream
        does not depend on qtab values, so specs mostly coincide; checked against the registry).
Pass B: build every open month 2024-10, 2025-03..2026-10 once; evaluate every run's trial set (real + within-slot
        permutation null) and 50 per-pick within-slot resamples; additive per-spec accumulators (moments over day sums,
        10 two-month blocks). Rows dated > 2026-10-05 dropped. No live data. Educational only - not financial advice."""
import glob, json, os, sys, time
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, "/home/user/MCF")
sys.path.insert(1, os.path.join(HERE, "../../r1/compute"))
import numba
from mcf.research.generator import data as D, screen as S
from mcf.research.generator.spec import Spec, IND, WINDOWS, QUANT_LO, QUANT_HI
import fastscreen2 as F2

OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)
log = lambda *a: print(time.strftime("%H:%M:%S"), *a, flush=True)
CUT, CHK = 20261005, 20261007
NW = int(os.environ.get("DS_WORKERS", "3"))
MONTHS = [m for m in D.AD.months("all") if m <= "2026-10"]
assert not set(MONTHS) & set(D.AD.LOCKED_MONTHS)
BASEM = [m for m in MONTHS if m != "2026-10"]
assert len(BASEM) == 20
BLK = {m: i // 2 for i, m in enumerate(BASEM)}; BLK["2026-10"] = 9


def _base32(P_, window, min_adv):
    c = P_._winidx
    k = (window, float(min_adv))
    if k not in c:
        lo, hi = WINDOWS[window]
        tod = P_.a["tod"]
        c[k] = np.flatnonzero((tod >= lo) & (tod <= hi) & (P_.a["adv20"] >= min_adv)).astype(np.int32)
    return c[k]


F2._base = _base32


import pyarrow.dataset as pds, pyarrow.compute as pcp
_lib = D.AD._lib()
_orig_lm = _lib.load_month
CHUNK = None
K = int(os.environ.get("DS_CHUNKS", "3"))


def _lm(month, columns=None, context=False):
    if CHUNK is None:
        return _orig_lm(month, columns=columns, context=context)
    if month in _lib.LOCKED_MONTHS:
        raise PermissionError("locked")
    p = _lib.DATA / "frames" / f"month={month}"
    df = pds.dataset(str(p), format="parquet").to_table(columns=columns, filter=pcp.field("symbol").isin(CHUNK)).to_pandas()
    df["date"] = pd.to_datetime(df["date"]).dt.date
    if context:
        df = df.merge(_lib.load_context(month), on=["date", "tod"], how="left")
    return df.sort_values(["symbol", "date", "tod"], kind="mergesort").reset_index(drop=True)


_lib.load_month = _lm


def chunks_of(month):
    sy = pds.dataset(str(_lib.DATA / "frames" / f"month={month}"), format="parquet").to_table(columns=["symbol"]).column(0)
    u = sorted(set(pcp.unique(sy).cast("string").to_pylist()))
    return [u[i::K] for i in range(K)]


def month_days(month):
    c = _lib.load_context(month)
    return np.array(sorted({int(str(d).replace("-", "")) for d in c["date"]}), np.int64)


class MP:
    def __init__(self, res):
        self.a = res
        sym = res.pop("sym").astype(np.int64); date = res.pop("date").astype(np.int64)
        res.pop("sym_names", None)
        self.date = date
        self.sd = pd.factorize(sym * 100_000_000 + date)[0].astype(np.int32)
        self.day = pd.factorize(date)[0].astype(np.int32)
        self.n = len(date)
        self._winidx = {}
        slot = date * 2400 + res["tod"].astype(np.int64)
        self.order0 = np.argsort(slot, kind="stable").astype(np.int32)
        ss = slot[self.order0]
        self.brk = np.r_[0, np.flatnonzero(ss[1:] != ss[:-1]) + 1].astype(np.int64)
        self.cnt = np.diff(np.r_[self.brk, self.n]).astype(np.int64)
        self.st = np.empty(self.n, np.int32); self.ct = np.empty(self.n, np.int32)
        _fill(self.order0, self.brk, self.cnt, self.st, self.ct)


@numba.njit(cache=True)
def _fill(order0, brk, cnt, st, ct):
    for g in range(len(brk)):
        for q in range(brk[g], brk[g] + cnt[g]):
            st[order0[q]] = brk[g]
            ct[order0[q]] = cnt[g]


@numba.njit(cache=True)
def _shuffle(order0, brk, cnt, seed, pi):
    np.random.seed(seed)
    a = order0.copy()
    for g in range(len(brk)):
        b, n = brk[g], cnt[g]
        for i in range(n - 1, 0, -1):
            j = np.random.randint(0, i + 1)
            t = a[b + i]; a[b + i] = a[b + j]; a[b + j] = t
    for q in range(len(a)):
        pi[order0[q]] = a[q]


def mk(sp):
    return Spec(sp["side"], sp["window"], sp["geom"], float(sp["min_adv"]), [tuple(c) for c in sp["conds"]])


# real accumulators: n sumR T sumS sumS2 sumS3 sumS4 sumSN sumN2 | ntr sumtr nva sumva (<=10-07 check) -> 13 ; + nb10 sb10
# null accumulators: n sumR sumS2 sumSN sumN2 -> 5
def mom(r, d):
    if len(r) == 0:
        return np.zeros(9)
    u, inv = np.unique(d, return_inverse=True)
    Sd = np.bincount(inv, r); Nd = np.bincount(inv).astype(float)
    return np.array([len(r), r.sum(), len(Sd), Sd.sum(), (Sd ** 2).sum(), (Sd ** 3).sum(), (Sd ** 4).sum(),
                     (Sd * Nd).sum(), (Nd ** 2).sum()])


M = None; PI = None; MB = 0; CI = 0


DAYS = None


def eval_run(job):
    specs, seed, picks = job
    nd = len(DAYS)
    pi = np.empty(M.n, np.int32)
    _shuffle(M.order0, M.brk, M.cnt, (seed * 31 + MB * 7 + CI) % (2 ** 31), pi)
    dpos = np.searchsorted(DAYS, M.date)
    ok_day = M.date <= CUT
    RS = np.zeros((len(specs), nd)); RN = np.zeros((len(specs), nd), np.int32)
    NS = np.zeros((len(specs), nd)); NN = np.zeros((len(specs), nd), np.int32)
    CK = np.zeros((len(specs), 4))
    for i, s in enumerate(specs):
        idx = F2.spec_mask_idx(M, s)
        col = M.a[f"r_{s.side}_{s.geom}"]
        dt = M.date[idx]
        r = col[idx].astype(np.float64); f = np.isfinite(r)
        c = f & (dt <= CHK)
        tr_ = c & (dt <= 20251231); va_ = c & (dt > 20251231)
        CK[i] = [tr_.sum(), r[tr_].sum(), va_.sum(), r[va_].sum()]
        k = f & (dt <= CUT)
        dp = dpos[idx][k]
        RS[i] = np.bincount(dp, r[k], minlength=nd); RN[i] = np.bincount(dp, minlength=nd)
        ix2 = idx[ok_day[idx]]
        rn = col[pi[ix2]].astype(np.float64); fn = np.isfinite(rn)
        dp2 = dpos[ix2][fn]
        NS[i] = np.bincount(dp2, rn[fn], minlength=nd); NN[i] = np.bincount(dp2, minlength=nd)
    rng = np.random.default_rng(seed * 101 + MB * 7 + CI)
    PS = np.zeros((len(picks), 50, nd)); PN = np.zeros((len(picks), 50, nd), np.int32)
    for j, s in enumerate(picks):
        idx = F2.spec_mask_idx(M, s)
        idx = idx[ok_day[idx]]
        col = M.a[f"r_{s.side}_{s.geom}"]
        dp = dpos[idx]
        for b in range(50):
            jj = M.order0[M.st[idx].astype(np.int64) + (rng.random(len(idx)) * M.ct[idx]).astype(np.int64)]
            rr = col[jj].astype(np.float64); f = np.isfinite(rr)
            PS[j, b] = np.bincount(dp[f], rr[f], minlength=nd); PN[j, b] = np.bincount(dp[f], minlength=nd)
    return RS, RN, NS, NN, CK, PS, PN


def mom2(S_, N_):
    """moments over day sums along the last axis -> [..., 9]: n sumR T sumS sumS2 sumS3 sumS4 sumSN sumN2"""
    a = N_ > 0
    N_ = N_.astype(float)
    return np.stack([N_.sum(-1), S_.sum(-1), a.sum(-1), S_.sum(-1), (S_ ** 2).sum(-1), (S_ ** 3).sum(-1),
                     (S_ ** 4).sum(-1), (S_ * N_).sum(-1), (N_ ** 2).sum(-1)], -1)


TEST = bool(os.environ.get("DS_TEST"))
if TEST:
    OUT = OUT + "_test"; os.makedirs(OUT, exist_ok=True)

if __name__ == "__main__":
    runs = []
    for f in sorted(glob.glob(os.path.join(HERE, "runs", "*.json"))):
        d = json.load(open(f))
        if "picks" not in d:
            continue
        sd = d.get("seeds") or {}
        runs.append({"tag": os.path.basename(f)[:-5], "date": d["date"], "seed": d["seed"], "n_tried": d["n_tried"],
                     "n_seed": int(sd.get("screened") or 0),
                     "picks": [{"name": p["name"], "spec": p["spec"], "score": p["screen"].get("score"),
                                "train": p["screen"]["train"], "valid": p["screen"]["valid"],
                                "is_seed": bool(p["screen"].get("seed"))} for p in d["picks"]]})
    reg = {}
    for l in open(os.path.join(HERE, "registry.jsonl")):
        x = json.loads(l); reg.setdefault(x["d"], set()).add(x["k"])
    # ---- pass A: qtab
    qf = os.path.join(OUT, "qtab.json")
    names = [k for k in IND]
    if os.path.exists(qf):
        qtab = {k: {float(q): v for q, v in d.items()} for k, d in json.load(open(qf)).items()}
    else:
        rng = np.random.default_rng(20261222)
        samp = {k: [] for k in names}; ntr = 0
        trm = ["2025-06"] if TEST else [m for m in MONTHS if m <= "2025-12"]
        for m in trm:
            for ch in chunks_of(m):
                CHUNK = ch
                res = D.build_month(m)
                n = len(res["tod"]); ntr += n
                take = np.flatnonzero(rng.random(n) < 0.03)
                for k in names:
                    if k in res:
                        samp[k].append(res[k][take])
                del res
            CHUNK = None
            log("A", m)
        qtab = {}
        for k in names:
            if not samp[k]:
                continue
            v = np.concatenate(samp[k]).astype(np.float64); v = v[np.isfinite(v)]
            if len(v) < 1000:
                continue
            qs = np.quantile(v, QUANT_LO + QUANT_HI)
            qtab[k] = {q: float(x) for q, x in zip(QUANT_LO + QUANT_HI, qs)}
        json.dump(qtab, open(qf, "w"))
        log("qtab done, train rows", ntr)
    # ---- trial sets
    jobs, meta = [], []
    for run in (runs[:2] if TEST else runs):
        seen = set().union(*[v for k, v in reg.items() if k < run["date"]] or [set()])
        nr = 40 if TEST else run["n_tried"] - run["n_seed"]
        specs, rej = S.generate(qtab, nr, run["seed"], seen, set(), log=lambda *a: None)
        keys = [s.key() for s in specs]; ks = set(keys)
        ps = [mk(p["spec"]) for p in run["picks"]]; pk = [s.key() for s in ps]
        allspecs = specs + [s for s, k in zip(ps, pk) if k not in ks]
        jobs.append((allspecs, run["seed"], ps))
        meta.append({"tag": run["tag"], "date": run["date"], "seed": run["seed"], "n_tried": run["n_tried"],
                     "n_seed": run["n_seed"], "n_random_regen": len(specs), "regen_rej": rej,
                     "regen_in_registry": len(ks & reg.get(run["date"], set())), "registry_that_date": len(reg.get(run["date"], set())),
                     "keys": [s.key() for s in allspecs], "picks": [{**p, "key": k, "in_regen": k in ks} for p, k in zip(run["picks"], pk)]})
        log("trial", run["tag"], len(allspecs), "regen in registry", meta[-1]["regen_in_registry"], "/", len(specs),
            "picks in regen", sum(k in ks for k in pk), "/", len(pk))
    REAL = [np.zeros((len(j[0]), 33)) for j in jobs]; NULL = [np.zeros((len(j[0]), 5)) for j in jobs]
    PZ = [np.zeros((len(j[2]), 50, 5)) for j in jobs]
    from multiprocessing import get_context
    for mi, m in enumerate(["2025-06", "2026-10"] if TEST else MONTHS):
        t0 = time.time()
        DAYS = month_days(m); MB = BLK[m]; nd = len(DAYS)
        acc = None
        for CI, ch in enumerate(chunks_of(m)):
            CHUNK = ch
            M = MP(D.build_month(m))
            with get_context("fork").Pool(NW) as pool:
                outs = pool.map(eval_run, jobs, chunksize=1)
            del M
            if acc is None:
                acc = [list(o) for o in outs]
            else:
                for a_, o in zip(acc, outs):
                    for q in range(7):
                        a_[q] = a_[q] + o[q]
            del outs
        CHUNK = None
        for i, (RS, RN, NS, NN, CK, PS, PN) in enumerate(acc):
            mr = mom2(RS, RN)
            REAL[i][:, :9] += mr
            REAL[i][:, 9:13] += CK
            REAL[i][:, 13 + MB] += mr[:, 0]; REAL[i][:, 23 + MB] += mr[:, 1]
            NULL[i] += mom2(NS, NN)[:, [0, 1, 4, 7, 8]]
            PZ[i] += mom2(PS, PN)[..., [0, 1, 4, 7, 8]]
        del acc
        log("B", m, "days", nd, "secs", round(time.time() - t0))
    for i, mt in enumerate(meta):
        np.savez_compressed(os.path.join(OUT, mt["tag"] + ".npz"), real=REAL[i], null=NULL[i], pz=PZ[i],
                            keys=np.array(mt["keys"]))
        mt.pop("keys")
        json.dump(mt, open(os.path.join(OUT, mt["tag"] + ".meta.json"), "w"), indent=1, default=str)
    log("done")
