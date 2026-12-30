"""SETUP PULSE 2: per-setup priming counts + after-T book R from the generator quick-screen panel (2-year history).
Run with PYTHONPATH=<code worktree> (data symlinked as the generator does). Never reads the locked block
(build_month refuses it). Educational only - not financial advice. Research only."""
import glob, os, re, sys, ast
from pathlib import Path
import numpy as np, pandas as pd

TS = (1000, 1030, 1100)
CTX = ("spy_fo", "qqq_fo", "breadth", "breadth_open")


def load_setups(code_root):
    out = []
    for f in sorted(glob.glob(str(Path(code_root) / "research/generator/modules/GEN-*.py"))):
        t = open(f).read()
        conds = ast.literal_eval(re.search(r"CONDS = (\[.*?\n\])", t, re.S).group(1))
        w = re.search(r"WINDOW = \((\d+), (\d+)\)", t).groups()
        out.append(dict(id=os.path.basename(f)[:-3], side=re.search(r"SIDE = '(\w+)'", t).group(1),
                        geom=re.search(r"GEOM = '(\w+)'", t).group(1), w0=int(w[0]), w1=int(w[1]),
                        adv=float(re.search(r"MIN_ADV = ([\d.e+]+)", t).group(1)), conds=conds))
    return out


def cmp(a, op, v):
    v = np.float32(v)
    with np.errstate(invalid="ignore"):
        return {"<=": a <= v, "<": a < v, ">=": a >= v, ">": a > v}.get(op, a == v) if op != "==" else a == v


def month_job(args):
    month, code_root = args
    sys.path.insert(0, code_root)
    from mcf.research.generator.data import build_month
    S = load_setups(code_root)
    names = sorted({c[0] for s in S for c in s["conds"] if c[0] not in CTX})
    p = build_month(month, names=names)
    date, tod, adv = p["date"], p["tod"].astype(np.int32), p["adv20"]
    days, di = np.unique(date, return_inverse=True)
    nd = len(days)
    sd = p["sym"].astype(np.int64) * 100_000_000 + date.astype(np.int64)
    cache = {}
    rows = []
    early = {T: tod <= T for T in TS}
    for k, s in enumerate(S):
        miss = np.zeros(len(tod), np.int8); miss_st = np.zeros(len(tod), np.int8); nst = 0
        for nm, op, v in s["conds"]:
            key = (nm, op, v)
            if key not in cache:
                cache[key] = ~cmp(p[nm].astype(np.float32), op, v)
            miss += cache[key]
            if nm not in CTX:
                miss_st += cache[key]; nst += 1
        el = adv >= s["adv"]
        fire = el & (miss == 0) & (tod >= s["w0"]) & (tod <= s["w1"])
        idx = np.flatnonzero(fire)
        _, first = np.unique(sd[idx], return_index=True)
        idx = idx[first]
        r = p[f"r_{s['side']}_{s['geom']}"][idx].astype(np.float64)
        ok = np.isfinite(r); idx, r = idx[ok], r[ok]
        for T in TS:
            e = el & early[T]
            a = r[tod[idx] > T]; ad = di[idx][tod[idx] > T]
            d = dict(elig=np.bincount(di[e], minlength=nd), near=np.bincount(di[e & (miss == 1)], minlength=nd),
                     fired=np.bincount(di[e & (miss == 0)], minlength=nd),
                     st_nf=np.bincount(di[e & (miss_st <= 1)], minlength=nd) if nst >= 2 else np.full(nd, -1),
                     book_r=np.bincount(ad, a, minlength=nd), book_n=np.bincount(ad, minlength=nd))
            df = pd.DataFrame(d); df["date"] = days; df["T"] = T; df["k"] = k
            rows.append(df)
    return pd.concat(rows, ignore_index=True)


if __name__ == "__main__":
    code_root, outdir = sys.argv[1], Path(sys.argv[2])
    outdir.mkdir(parents=True, exist_ok=True)
    sys.path.insert(0, code_root)
    from mcf.research.arena import data as AD
    ms = [m for m in AD.months("all") if not (outdir / f"{m}.parquet").exists()]
    if len(sys.argv) > 3:
        ms = ms[: int(sys.argv[3])]
    from multiprocessing import get_context
    with get_context("spawn").Pool(3) as pool:
        for m, df in zip(ms, pool.imap(month_job, [(m, code_root) for m in ms])):
            df.to_parquet(outdir / f"{m}.parquet"); print(m, len(df), flush=True)
    S = load_setups(code_root)
    pd.DataFrame([{**{k: v for k, v in s.items() if k != "conds"}, "n_cond": len(s["conds"]),
                   "n_stock": sum(c[0] not in CTX for c in s["conds"]), "conds": repr(s["conds"])} for s in S]
                 ).rename_axis("k").to_csv(outdir / "setups_meta.csv")
