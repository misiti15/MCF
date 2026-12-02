"""ROUND 13 single scoring run (after the PREREG commit; verifies PREREG.sha256 first). For each frozen config, split
(CHECK, T2) and cost view (LIVE = LIVE-L official; P11HI = proposal, info; LR8S = LR8 + spread): portfolio-day stats,
strict bar, SOLID, deflated Sharpe, one-big-day check, per-unit / per-family contribution, and the random-portfolio
control: 1,000 random unit sets of the config's size drawn from every unit with >= 30 FIT trades, weighted by the same
FIT recipe (method, long/short rule, cap), accepted only when the set's split trades/day is within +-30 % of the
config's (equal size and turnover); p95 of R per weighted trade, per cost view.
    python score13.py <scratch dir>
Educational only - not financial advice."""
import hashlib
import json
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import lib13 as L  # noqa: E402

S1 = HERE.parent
N_ROUND = 600 + 6       # two FIT grid runs (300 cells each: LW-shrunk, then fixed-shrink covariance) + the 6 frozen configs
N_RAND, MAX_TRY, TOL = 1000, 60000, 0.30
VIEWS = ("LIVE", "P11HI", "LR8S")


def verify():
    for line in (HERE / "PREREG.sha256").read_text().splitlines():
        if line.strip():
            h, f = line.split()
            assert hashlib.sha256((HERE / f).read_bytes()).hexdigest() == h, f"hash mismatch {f}"


def main(S):
    verify()
    S = Path(S)
    D = pickle.load(open(S / "daily.pkl", "rb"))
    meta = pickle.load(open(S / "meta.pkl", "rb"))
    CF = json.load(open(HERE / "out" / "configs13.json"))
    fit9 = json.load(open(S1 / "round9/out/fit_frozen_results.json"))
    fit10 = json.load(open(S1 / "round10/out/fit_frozen_results.json"))
    IPU = L.inplay_stats(fit9, fit10, [u for u in meta.index if meta.loc[u, "family"] == "INPLAY"])
    NT = L.N_PRIOR + N_ROUND
    rng = np.random.default_rng(20261202)
    res, log = {}, []
    for cid, cfg in CF.items():
        cap = cfg["cap"]
        X, U = L.fit_units(D["FIT"], cap, IPU)
        pool = list(U.index[(U.n >= L.MIN_N) & (U.sd > 0)])
        w = cfg["units"]
        k = len(w)
        for sp in ("CHECK", "T2"):
            R = D[sp]
            C = R[f"cap{cap}_cnt" if cap else "cnt"]
            Ms = {v: R[f"cap{cap}_{v}" if cap else v] for v in VIEWS}
            tpd = float(C[list(w)].to_numpy().sum() / len(C))
            rr = {v: [] for v in VIEWS}
            tries = acc = 0
            while acc < N_RAND and tries < MAX_TRY:
                tries += 1
                draw = list(rng.choice(pool, size=k, replace=False))
                tp = float(C[draw].to_numpy().sum() / len(C))
                if not (abs(tp / tpd - 1) <= TOL):
                    continue
                wr = L.build(cfg, X, U, meta, units=draw)
                acc += 1
                for v in VIEWS:
                    P, Wn = L.port(Ms[v], C, wr)
                    rr[v].append(float(P.sum() / Wn.sum()))
            for v in VIEWS:
                P, Wn = L.port(Ms[v], C, w)
                s = L.pstats(P, Wn, R["spy_oc"], NT)
                p95 = float(np.quantile(rr[v], 0.95)) if rr[v] else float("nan")
                st, so = L.strict(s, p95), L.solid(s)
                s.update(rand_n=len(rr[v]), rand_tries=tries, rand_mean=float(np.mean(rr[v])) if rr[v] else None,
                         rand_p95=p95, strict=st, strict_n=int(sum(st.values())), strict_pass=all(st.values()),
                         solid=so, solid_n=int(sum(so.values())), solid_pass=all(so.values()), tpd_raw=tpd,
                         long_tot=float(sum(w[u] * Ms[v][u].sum() for u in w if meta.loc[u, "side"] == "long")),
                         short_tot=float(sum(w[u] * Ms[v][u].sum() for u in w if meta.loc[u, "side"] == "short")),
                         inplay_tot=float(sum(w[u] * Ms[v][u].sum() for u in w if meta.loc[u, "family"] == "INPLAY")),
                         contrib=L.contrib(Ms[v], w, meta))
                res[f"{cid}|{sp}|{v}"] = s
                line = (f"{cid} {sp:5s} {v:5s} k {k:3d} tpd {tpd:6.1f} r {s['r']:+.4f} t {s['t']:+.2f} gd {s['green_d']:.0%} "
                        f"gw {s['green_w']:.0%} pm {s['pos_m']:.0%} Sh {s['sharpe']:+.2f} rand p95 {p95:+.4f} "
                        f"strict {s['strict_n']}/9 solid {s['solid_n']}/5 dsr {s['dsr']:.3f}")
                print(line, flush=True); log.append(line)
    json.dump(res, open(HERE / "out" / "results13.json", "w"), indent=1, default=float)
    (HERE / "out" / "score_log.txt").write_text("\n".join(log) + "\n")


if __name__ == "__main__":
    main(sys.argv[1])
