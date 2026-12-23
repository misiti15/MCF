"""B3 shared code: panel loader, spec scoring, statistics. 2-year screen. Educational only - not financial advice.
Env: B3_PANEL = folder of the dumped generator panel (.npy), MCF_ROOT = trunk checkout with mcf/research/generator."""
import os, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, os.environ.get("MCF_ROOT", "/home/user/trunk"))
from mcf.research.generator import screen as SC
from mcf.research.generator.spec import CONTEXT, WINDOWS, GEOMS, ADV_FLOORS, SIDES, Spec

EXCL = {"2026-12-02", "2026-12-15", "2025-07-03", "2025-11-28", "2025-12-24", "2026-11-27", "2026-12-03", "2026-12-16"}
STOP = {"t05s1": 1., "t1s1": 1., "t1s05": .5, "t05s05": .5, "hold": 1., "holdtr": 1.}
SEEDS = range(2026122501, 2026122513)


class Panel:
    def __init__(self, path=None):
        d = Path(path or os.environ["B3_PANEL"])
        self.a = {p.stem[2:]: np.load(p, mmap_mode="r") for p in d.glob("a_*.npy")}
        for k in ("sd", "sym_codes", "day", "split"):
            setattr(self, k, np.load(d / f"{k}.npy", mmap_mode="r"))
        self.days = pd.read_csv(d / "days.csv", dtype=str)["date"].to_numpy(object)
        self.sym_names = pd.read_csv(d / "syms.csv", dtype=str, keep_default_na=False)["symbol"].to_numpy(object)
        assert not any("2024-11-01" <= x <= "2025-02-28" for x in self.days), "locked block"
        self.n, self.n_days = len(self.sd), len(self.days)
        self.keep = np.array([x not in EXCL and x <= "2026-12-22" and not "2025-03-03" <= x <= "2025-03-21" for x in self.days])
        assert self.days[self.keep].max() == "2026-12-22"
        self.fit = self.keep & (self.days <= "2025-12-31")
        self.valid = self.keep & (self.days > "2025-12-31")
        self.late = self.valid & (self.days >= "2026-10-01")

    def bar(self, idx=slice(None)):
        t = np.asarray(self.a["tod"][idx], np.int32)
        return (t // 100 * 60 + t % 100 - 590) // 5

    def r(self, side, geom, idx=slice(None), lr8=True):
        r = np.asarray(self.a[f"r_{side}_{geom}"][idx], np.float32)
        if not lr8:
            return r
        bp = 25. * np.asarray(self.a["atr_d_pct"][idx], np.float32)           # 1R in bp of price
        stop = np.ones(r.shape, bool) if geom == "holdtr" else (r <= -STOP[geom])      # trail exits cannot be told apart: charge all
        return r - ((1.4 if side == "short" else .2) + 3. * stop) / bp


def draw(P, pool_keys, registry_keys, n=3000, seeds=SEEDS):
    from types import SimpleNamespace
    shim = SimpleNamespace(a=P.a, split=np.asarray(P.split))
    seen, out = set(pool_keys) | set(registry_keys), []
    for sd in seeds:
        sp, _ = SC.generate(SC.quantile_table(shim, seed=sd), n, sd, seen, set())
        seen |= {s.key() for s in sp}
        out += [(sd, s) for s in sp]
    return out


def day_stats(N, S):
    """Per-spec concentration stats from per-day trade counts N and R sums S (specs x days)."""
    N, S = np.asarray(N, float), np.asarray(S, float)
    n, tot = N.sum(1), S.sum(1)
    with np.errstate(all="ignore"):
        avg = tot / n
        se = np.sqrt(((S - N * avg[:, None]) ** 2).sum(1)) / n
        top = np.argsort(-np.where(N > 0, S, -np.inf), 1)[:, :2]
        i = np.arange(len(S))
        b1, b2 = S[i, top[:, 0]], S[i, top[:, 1]]
        k = (N > 0).sum(1)
        m = np.where(N > 0, S / np.where(N > 0, N, 1), np.nan)
        eq = np.nanmean(m, 1)
        f = pd.DataFrame(dict(n=n, days=k, avg=avg, t=avg / se, share=np.where(tot > 0, b1 / tot, np.nan),
                                 wo1=(tot - b1) / (n - N[i, top[:, 0]]), wo2=(tot - b1 - b2) / (n - N[i, top[:, 0]] - N[i, top[:, 1]]),
                                 eq=eq, eq_t=eq / (np.nanstd(m, 1, ddof=1) / np.sqrt(k)), eff=n ** 2 / (N ** 2).sum(1)))
    f.loc[f.days < 2, "wo1"] = np.nan
    f.loc[f.days < 3, "wo2"] = np.nan
    return f
