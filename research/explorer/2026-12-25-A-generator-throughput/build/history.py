"""A10 build 5 (2-year screen engine). Reuses forward.py; at most 2 worker processes.
  python -B history.py forward   run forward.py's own main() unchanged (needs A10_FROZEN=1) -> forward.npz
  python -B history.py history   N, S (R after costs incl. LR8), C (average stock, same costs) per spec x session, 2025-03-24..2026-10-07 -> history.npz
  python -B history.py check     plumbing checks of both files: shapes, days, counts, parity. Prints no average R.
Windows are cut by whole sessions, so results equal a single pass. Educational only - not financial advice."""
import os, sys
from multiprocessing import get_context
import numpy as np, pandas as pd
import forward as F
from panel import END_SCREEN, PANEL, SC, Panel

START = "2025-03-24"
NW = 8
CTX = get_context("fork")


class Two:
    @staticmethod
    def Pool(_n):
        return CTX.Pool(2)


F.get_context = lambda _m: Two


def one(s):
    """forward.one without the gross parts (gross R exists only from 2026-09 on)."""
    P, o = F.P, f"{s.side}_{s.geom}"
    i = SC.spec_first_idx(P, s)
    v = P.lr8(s.side, s.geom, i)
    ok = np.isfinite(v)
    i, v = i[ok], v[ok]
    d, k = F.COL[P.day[i]], len(P.ds)
    f = lambda x: np.bincount(d, np.asarray(x, float), minlength=k).astype(np.float32)
    return np.bincount(d, minlength=k).astype(np.int32), f(v), f(P.control("x:lr8_" + o, i))


def chunk(ss):
    return [one(s) for s in ss]


def setup(ok, specs):
    P = F.P = Panel(ok, subset=True)
    P.ds = np.array(sorted(P.days[P.day_ok]))
    F.COL = np.array([np.searchsorted(P.ds, d) if g else -1 for d, g in zip(P.days, P.day_ok)])
    for o in sorted({f"{s.side}_{s.geom}" for s in specs}):
        P.control("x:lr8_" + o, np.empty(0, np.int64))


def run(specs):
    ch = [specs[i:i + 200] for i in range(0, len(specs), 200)]
    with CTX.Pool(2) as pool:
        r = [x for c in pool.imap(chunk, ch) for x in c]
    return [np.stack([x[j] for x in r]) for j in range(3)]


def parity(specs, N, S, C, n, seed):
    """Stored rows of the current window against screen.evaluate (asserts only)."""
    P, m = F.P, 0
    for j in np.random.default_rng(seed).choice(len(specs), n, replace=False):
        s = specs[j]
        e = SC.evaluate(P, s, keep_keys=True)
        assert N[j].sum() == e["all"]["n"] == len(e["_keys"]) and (N[j] > 0).sum() == e["all"]["days"], j
        if not e["all"]["n"]:
            continue
        i = SC.spec_first_idx(P, s)
        i = i[np.isfinite(P.lr8(s.side, s.geom, i))]
        r = P.a[f"r_{s.side}_{s.geom}"][i].astype(np.float64)
        top = r - P.lr8(s.side, s.geom, i)
        assert (top > 0).all() and abs((S[j].sum() + top.sum()) / len(i) - e["all"]["exp_r"]) < 2e-4, j
        # control by brute force on one trade: every finite row at the same date and minute
        q = i[len(i) // 2]
        same = np.flatnonzero((P.day == P.day[q]) & (P.a["tod"] == P.a["tod"][q]))
        b = np.nanmean(P.lr8(s.side, s.geom, same).astype(np.float64))
        assert abs(b - P.control(f"x:lr8_{s.side}_{s.geom}", np.array([q]))[0]) < 1e-5, j
        m += 1
    return m


def history():
    f, specs = F.load_specs()
    all_days = pd.read_csv(PANEL / "days.csv", dtype=str)["date"]
    early = np.array(sorted(all_days[all_days < START]))
    days = np.array(sorted(all_days[(all_days >= START) & (all_days <= END_SCREEN)]))
    parts, n_early = [], None
    for w, ds in enumerate([early] + np.array_split(days, NW)):
        keep = set(ds)
        F.P = None
        setup(lambda d: d in keep, specs)
        assert list(F.P.ds) == list(ds) and ds[-1] <= END_SCREEN
        N, S, C = run(specs)
        m = parity(specs, N, S, C, 60, w)
        print("window", w, ds[0], ds[-1], len(ds), "sessions; parity on", m, "specs", flush=True)
        if w == 0:
            n_early = N.sum(1)                     # used only to tie the total trade count; not stored as sessions
        else:
            parts.append((N, S, C))
    N, S, C = (np.concatenate([p[j] for p in parts], 1) for j in range(3))
    np.savez_compressed(PANEL / "history.npz", days=days.astype(str), run=f.run.to_numpy(str), key=f.key.to_numpy(str), N=N, S=S, C=C,
                        n_before=n_early.astype(np.int32))
    print("HISTORY-OK", N.shape, days[0], days[-1], flush=True)


def check():
    f, specs = F.load_specs()
    info = pd.read_csv(PANEL / "days.csv", dtype=str, keep_default_na=False).set_index("date")
    H = dict(np.load(PANEL / "history.npz"))
    d = H["days"]
    N = H["N"]
    assert (H["run"] == f.run.to_numpy(str)).all() and (H["key"] == f.key.to_numpy(str)).all()
    v = d > "2025-12-31"
    dv = N[:, v].sum(1) - f.valid_n.to_numpy()
    da = N.sum(1) + H["n_before"] - f.all_n.to_numpy()
    dd = (N[:, v] > 0).sum(1) - f.valid_days.to_numpy()
    print("history", N.shape, "2026 sessions", int(v.sum()), "| specs whose count differs from specs.parquet: valid_n", int((dv != 0).sum()),
          "valid_days", int((dd != 0).sum()), "all_n", int((da != 0).sum()), "| total valid trades", int(N[:, v].sum()), int(f.valid_n.sum()))
    print("history flags", info.loc[d, "flag"][lambda x: x != ""].to_dict())
    T = dict(np.load(PANEL / "forward_test.npz"))
    pos = {k: i for i, k in enumerate(zip(H["run"], H["key"]))}
    r = [pos[k] for k in zip(T["run"], T["key"])]
    c = np.searchsorted(d, T["days"])
    assert (d[c] == T["days"]).all()
    print("history v forward_test:", len(r), "specs x", len(c), "days; N equal", bool((N[np.ix_(r, c)] == T["N"]).all()),
          "max abs diff S", float(np.abs(H["S"][np.ix_(r, c)] - T["S"]).max()), "C", float(np.abs(H["C"][np.ix_(r, c)] - T["C"]).max()))
    for a in ("S", "C"):
        assert H[a].dtype == np.float32 and np.isfinite(H[a]).all() and not H[a][N == 0].any()
    W = dict(np.load(PANEL / "forward.npz"))
    fd = W["days"]
    assert (W["run"] == H["run"]).all() and (W["key"] == H["key"]).all() and list(fd) == sorted(info.index[info.forward == "1"])
    fl = info.loc[fd, "flag"].to_numpy(str)
    for a in ("S", "G", "C", "CG"):
        assert W[a].shape == W["N"].shape and W[a].dtype == np.float32 and np.isfinite(W[a]).all() and not W[a][W["N"] == 0].any()
    good = fd[fl == ""]
    print("forward", W["N"].shape, "flagged", dict(zip(fd[fl != ""], fl[fl != ""])), "| clean", len(good),
          "H1", int((good <= "2026-11-13").sum()), "H2", int((good >= "2026-11-16").sum()))
    print("clean days:", " ".join(good))
    print("days with no trade in any spec:", list(fd[W["N"].sum(0) == 0]), list(d[N.sum(0) == 0]))
    keep = set(fd)                                  # parity on the forward rows: asserts only, no R printed
    setup(lambda x: x in keep, specs)
    print("forward parity on", parity(specs, W["N"], W["S"], W["C"], 200, 99), "specs", flush=True)
    F.P.load_gross()
    bad = 0
    for j in np.random.default_rng(5).choice(len(specs), 200, replace=False):
        x = F.one(specs[j])
        bad += any(not np.array_equal(a, W[k][j]) for a, k in zip(x, ("N", "S", "G", "C", "CG")))
    print("forward rows recomputed 200, differing", bad)


if __name__ == "__main__":
    if sys.argv[1] == "forward":
        assert os.environ.get("A10_FROZEN") == "1"
        F.main()
    else:
        {"history": history, "check": check}[sys.argv[1]]()
