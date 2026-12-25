"""A10 build 4: per spec and session N, S (R after costs incl. LR8), G (gross R), C (average stock at the same date, minute,
side, exit, same LR8 costs) and CG (the same for gross R). 2-year screen engine.
FROZEN: days after 2026-10-07 are computed only with A10_FROZEN=1 (set once the pre-registration and code are frozen);
otherwise it runs on 2026-09-01..10-07 and writes forward_test.npz. Educational only - not financial advice."""
import os
from multiprocessing import get_context
import numpy as np, pandas as pd
from panel import END_SCREEN, PANEL, SC, Panel
from mcf.research.generator.spec import Spec
TEST = ("2026-09-01", END_SCREEN)
P = COL = None


def load_specs():
    import json
    f = pd.read_parquet(PANEL / "specs.parquet")
    return f, [Spec(s, w, g, float(a), [tuple(x) for x in json.loads(c)]) for s, w, g, a, c in zip(f.side, f.window, f.geom, f.min_adv, f.conds)]


def one(s):
    o = f"{s.side}_{s.geom}"
    i = SC.spec_first_idx(P, s)
    i = i[np.isfinite(P.lr8(s.side, s.geom, i))]
    d, k = COL[P.day[i]], len(P.ds)
    f = lambda v: np.bincount(d, np.asarray(v, float), minlength=k).astype(np.float32)
    g = P.gross[o][i]
    assert np.isfinite(g).all()
    return (np.bincount(d, minlength=k).astype(np.int32), f(P.lr8(s.side, s.geom, i)), f(g),
            f(P.control("x:lr8_" + o, i)), f(P.control("x:gross_" + o, i)))


def chunk(ss):
    return [one(s) for s in ss]


def setup(ok, specs):
    global P, COL
    P = Panel(ok, subset=True)
    P.load_gross()
    P.ds = np.array(sorted(P.days[P.day_ok]))
    COL = np.full(len(P.days), -1)
    for j, d in enumerate(P.days):
        if P.day_ok[j]:
            COL[j] = np.searchsorted(P.ds, d)
    for o in sorted({f"{s.side}_{s.geom}" for s in specs}):
        P.control("x:lr8_" + o, np.empty(0, np.int64)); P.control("x:gross_" + o, np.empty(0, np.int64))


def run(specs):
    ch = [specs[i:i + 100] for i in range(0, len(specs), 100)]
    with get_context("fork").Pool(4) as pool:
        r = [x for c in pool.imap(chunk, ch) for x in c]
    return {k: np.stack([x[j] for x in r]) for j, k in enumerate(("N", "S", "G", "C", "CG"))}


def parity(specs, n=200):
    """On the test days only: N and production R (LR8 taken off) must equal screen.evaluate, and gross >= net."""
    rng = np.random.default_rng(7)
    m = 0
    for j in rng.choice(len(specs), min(n, len(specs)), replace=False):
        s = specs[j]
        N, S, G, C, _ = one(s)
        e = SC.evaluate(P, s)
        i = SC.spec_first_idx(P, s)
        top = (P.a[f"r_{s.side}_{s.geom}"][i].astype(np.float64) - P.lr8(s.side, s.geom, i))
        assert N.sum() == e["all"]["n"] and (N > 0).sum() == e["all"]["days"], s
        if N.sum():
            assert abs((S.sum() + np.nansum(top)) / N.sum() - e["all"]["exp_r"]) < 2e-4, s
            x = P.a[f"r_{s.side}_{s.geom}"][i].astype(np.float64)
            x = x - P.control(f"{s.side}_{s.geom}", i)
            if e["excess_valid"] is not None:
                assert abs(np.nanmean(x) - e["excess_valid"]) < 2e-4, s
            assert G.sum() >= S.sum() - 1e-3 * N.sum(), s
            m += 1
    print("parity ok on", m, "specs with trades", flush=True)


def main():
    frozen = os.environ.get("A10_FROZEN") == "1"
    f, specs = load_specs()
    setup(lambda d: TEST[0] <= d <= TEST[1], specs)
    parity(specs)
    if frozen:
        setup(lambda d: d > END_SCREEN, specs)
        assert P.ds[0] > END_SCREEN
        name = "forward.npz"
    else:
        rng = np.random.default_rng(1)
        j = np.sort(rng.choice(len(specs), 3000, replace=False))
        f, specs = f.iloc[j], [specs[i] for i in j]
        assert P.ds[-1] <= END_SCREEN
        name = "forward_test.npz"
    out = run(specs)
    np.savez_compressed(PANEL / name, days=P.ds.astype(str), run=f.run.to_numpy(str), key=f.key.to_numpy(str), **out)
    print("FORWARD-OK", name, out["N"].shape, P.ds[0], P.ds[-1], "trades", int(out["N"].sum()))


if __name__ == "__main__":
    main()
