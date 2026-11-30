"""TP1-REWORK-1130 Primary book (PREREG.md, engine 2): research/primshorts_1126/booksim.py unchanged on the bench lots
(lots_tp.parquet from tp_score.py), Monday roster RW3 + RW5 + NM-ETF, with and without L3-fromopen; base vs each skip
config (skipped lots are removed before the book). Shorts LIVE-L, NM-ETF LR8 research. Open marks = 1-minute close path
less the lot's full cost (as primshorts bench_book). Locked block never read (asserted).
Usage (repo root): python research/tp1_rework_1130/tp_book.py WORK.  Educational only - not financial advice."""
import sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd, pyarrow.dataset as pads

HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "research/primshorts_1126")); sys.path.insert(0, str(HERE))
from booksim import sim_day  # noqa: E402
from gaps import CONFIGS  # noqa: E402
W = Path(sys.argv[1]); TZ = "America/New_York"; LOCK = ("2024-11-01", "2025-02-28")
HIST, FRESH = Path("/home/user/MCF/data/cache_hist/1Min"), Path("/home/user/MCF/data/cache_fresh/1Min")
ROSTER = ["L3-gap-slope-fromopen-FD", "RW3-gapdn-rsi5pop-flowsell-short-FD", "RW5-heat30-flowsell-rsi5pop-gapdn-short-FD",
          "NM-ETF-late-dip-di-long"]


def load(sym, src):
    p = src / f"{sym}.parquet"
    if not p.exists(): return None
    f = pads.field("__index_level_0__")
    b = pads.dataset(str(p)).to_table(filter=(f < pd.Timestamp(LOCK[0], tz=TZ)) | (f >= pd.Timestamp("2025-03-01", tz=TZ)),
                                      columns=["close", "__index_level_0__"]).to_pandas()
    if "__index_level_0__" in b.columns: b = b.set_index("__index_level_0__")
    b.index = pd.DatetimeIndex(b.index).tz_convert(TZ); b = b.sort_index()
    d = np.unique(b.index.date.astype(str)); assert not ((d >= LOCK[0]) & (d <= LOCK[1])).any()
    return b


def grid(b, d):
    ix = np.flatnonzero(b.index.date.astype(str) == d)
    if not len(ix): return None
    mm = (b.index.hour[ix] * 60 + b.index.minute[ix]).to_numpy() - 570; ok = (mm >= 0) & (mm < 390)
    if not ok.any(): return None
    g = np.full(390, np.nan); g[mm[ok]] = b["close"].to_numpy(float)[ix][ok]
    return pd.Series(g).ffill().bfill().to_numpy()


def pjob(args):
    sym, T = args; res = []
    for src, sub in ((HIST, T[T.date >= "2024-09-16"]), (FRESH, T[T.date < "2024-09-16"])):
        if not len(sub): continue
        b = load(sym, src)
        if b is None: continue
        G = {d: grid(b, d) for d in sorted(sub.date.unique())}
        for r in sub.itertuples():
            g = G.get(r.date)
            if g is None: continue
            a, z = int(r.em) - 570, min(int(r.xm), 955) - 570
            res.append((r.Index, g[a:max(a + 1, z)].astype(np.float32)))
    return res


def run(job):
    roster, cfg = job
    C = CT[CT.setup.isin(roster)]
    if cfg != "base": C = C[~C[cfg]]
    sidx = {s: i for i, s in enumerate(roster)}; N = len(roster)
    rows = []
    for d, g in C.groupby("date"):
        si = g.setup.map(sidx).to_numpy(); side = g.side.to_numpy(float); ent = g.entry.to_numpy(float); risk = g.risk.to_numpy(float)
        rr = g.r_book.to_numpy(float); lc = (g.r_gross - g.r_book).to_numpy(float)
        em = g.em.to_numpy(int); xm = g.xm.to_numpy(int); off = g.off.to_numpy(int); n = g.n.to_numpy(int)

        def markf(o, m):
            j = np.clip(m - em[o], 0, n[o] - 1)
            return side[o] * (PATH[off[o] + j] - ent[o]) / risk[o] - lc[o]
        R, taken, tot, tr = sim_day(si, pd.factorize(g.symbol)[0], side, ent, risk, lc, em, xm, rr, markf, N, np.ones(N), np.zeros(N, bool))
        rows.append(dict(date=d, R=tot, lots=int(taken.sum())))
    out = pd.DataFrame(rows)
    return job, out


if __name__ == "__main__":
    x0 = pd.read_parquet(W / "lots_tp.parquet")
    PER = x0.groupby("date").per.first().to_dict()       # calendar = every session with any bench lot
    x = x0[x0.setup.isin(ROSTER)].reset_index(drop=True)
    d_ = x.date.astype(str); assert not ((d_ >= LOCK[0]) & (d_ <= LOCK[1])).any()
    x["r_book"] = np.where(x.side < 0, x.r_live, x.r_lr8)
    if not (W / "paths.npy").exists():
        paths = {}
        with Pool(3) as p:
            for res in p.imap_unordered(pjob, [(s, g) for s, g in x.groupby("symbol")], chunksize=8):
                for i, a in res: paths[i] = a
        x = x[x.index.isin(paths.keys())].copy()
        off, n, arr, pos = [], [], [], 0
        for i in x.index:
            a = paths[i]; off.append(pos); n.append(len(a)); arr.append(a); pos += len(a)
        x["off"], x["n"] = off, n
        np.save(W / "paths.npy", np.concatenate(arr).astype(np.float32)); x.to_parquet(W / "book_lots.parquet")
    CT = pd.read_parquet(W / "book_lots.parquet")
    CT = CT.sort_values(["date", "em", "setup", "symbol"], kind="mergesort").reset_index(drop=True)
    PATH = np.load(W / "paths.npy", mmap_mode="r")
    rosters = {"RW3+RW5+NM-ETF+L3": ROSTER, "RW3+RW5+NM-ETF": ROSTER[1:]}
    jobs = [(tuple(r), c) for r in rosters.values() for c in ["base"] + CONFIGS]
    allc = sorted(PER)
    res = {}
    with Pool(3) as p:
        for (r, c), out in p.imap_unordered(run, jobs):
            res[(r, c)] = out.set_index("date").reindex(allc, fill_value=0.0)
    rows = []
    for name, r in rosters.items():
        b = res[(tuple(r), "base")]
        for c in ["base"] + CONFIGS:
            o = res[(tuple(r), c)]
            for per in ("CHECK", "T2", "FIT"):
                ds = [d for d in allc if PER[d] == per]
                ob, oo = b.loc[ds, "R"], o.loc[ds, "R"]; dd = oo - ob
                rows.append(dict(roster=name, cfg=c, per=per, sessions=len(ds), R_week=oo.mean() * 5, dR_week=dd.mean() * 5,
                                 t_paired=dd.mean() / (dd.std(ddof=1) / np.sqrt(len(dd))) if dd.std() > 0 else np.nan,
                                 lots=int(o.loc[ds, "lots"].sum()), red=int((oo < 0).sum()), worst5=oo.nsmallest(5).sum(),
                                 wo_best_week=(oo.sum() - oo.max()) / len(ds) * 5))
    R = pd.DataFrame(rows); R.round(3).to_csv(HERE / "book_results.csv", index=False)
    pd.set_option("display.width", 250)
    txt = R.round(3).to_string(index=False)
    (HERE / "book_out.txt").write_text(txt + "\n\nEducational only - not financial advice.\n"); print(txt)
