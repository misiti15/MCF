"""ROUND 8 single scoring run of the frozen configs (PREREG.md).
  python final8.py SPLIT [SPLIT ...]  -> out/results_SPLIT.json, out/trades_SPLIT.csv.gz, out/score_log.txt
Primary: fill rule N, full LIVE-L non-spread cost, no rebates. Also reported: rule P (pessimistic queue), rule NL
(+1 s latency), the 'adj' cost view, the random-direction control (same names, random side, 200 reps; strict bar =
beat its p95), the random-name control (T5 only), fill / adverse-selection diagnostics, deflated Sharpe.
Educational only - not financial advice."""
import hashlib, json, math, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
import r8lib as L
import book8 as B

HERE = L.HERE
CUM_BEFORE = 3_074_356
ROUND8_TRIALS = 173
CFG = {"R8A": dict(set="T5", K=5, C=2, H="close", X="P"),
       "R8B": dict(set="T5", K=1, C=2, H="close", X="P"),
       "R8C": dict(set="T5", K=5, C=10, H=30, X="P"),
       "R8D": dict(set="F5", K=2, C=5, H=15, X="P"),
       "R8E": dict(set="T5", K=5, C=5, H=60, X="M")}
HASHED = ["PREREG.md", "r8lib.py", "book8.py", "final8.py", "sig8.py", "tick8.py", "days8.py", "out/days.json",
          "../round6/r6lib.py"]


def check_hashes():
    ref = dict(l.split("  ")[::-1] for l in open(HERE / "PREREG.sha256").read().split("\n") if l.strip())
    out = []
    for f in HASHED:
        if f == "PREREG.md":
            continue
        h = hashlib.sha256(open(HERE / f, "rb").read()).hexdigest()
        out.append(f"{f} {'OK' if ref.get(f) == h else 'MISMATCH'}")
    return out


def score(split):
    sim, days = B.load(split)
    res = {"split": split, "days": len(days), "configs": {}}
    trades = []
    for k, cfg in CFG.items():
        r = {"cfg": cfg}
        for rule in ("N", "P", "NL"):
            T = L.trades_from(sim, cfg, rule)
            s = L.dstats(T, days)
            r[rule] = s; r[rule + "_diag"] = B.diag(T); r[rule + "_adj"] = L.dstats(T, days, "R_adj")
            if rule == "N":
                trades.append(T.assign(cfg=k, split=split))
                mean, p95 = B.sign_control(sim, cfg, days, "N")
                r["sign_ctrl_mean"], r["sign_ctrl_p95"] = mean, p95
                r["rand_names"] = B.rand_names(sim, cfg, "N")
                st, ok = L.R6.strict(s, p95); so, sok = L.R6.solid(s)
                r["strict"], r["strict_pass"], r["solid"], r["solid_pass"] = st, ok, so, sok
                F = T[T.filled]
                ds = F.groupby("date").R.sum().reindex(sorted(days)).fillna(0.0)
                sr = ds.mean() / ds.std(ddof=1) if ds.std(ddof=1) > 0 else float("nan")
                dsr, emax = L.R6.deflated_sharpe(sr, len(ds), CUM_BEFORE + ROUND8_TRIALS,
                                                  skew=float(pd.Series(ds).skew()), kurt=float(pd.Series(ds).kurt() + 3))
                r["daily_sr"], r["deflated_sharpe"], r["emax_null_sr"] = float(sr), dsr, emax
            if rule == "P":
                _, p95p = B.sign_control(sim, cfg, days, "P", reps=100)
                r["P_strict"], r["P_strict_pass"] = L.R6.strict(s, p95p)
                r["P_solid"], r["P_solid_pass"] = L.R6.solid(s)
        res["configs"][k] = r
        print(split, k, {x: (round(r["N"].get(x), 3) if isinstance(r["N"].get(x), float) else r["N"].get(x)) for x in ("n", "r", "t", "green_days", "green_weeks")},
              "P", round(r["P"].get("r", np.nan), 3), "fill", round(r["N_diag"]["fill_rate"], 3), flush=True)
    # diagnostics: mid-to-mid move by hold over all signal orders (filled or not) and random names; bar IC
    dg = []
    for st, Hs in (("T5", L.HOLDS_T5), ("F5", L.HOLDS_F5)):
        for kind in ("sig", "rand"):
            s = sim[(sim.set == st) & sim.ok & (sim.kind == kind)]
            for H in Hs:
                if not len(s):
                    continue
                ss = s[np.isfinite(s[f"xb_{H}"])]
                for C in L.CANCELS:
                    if H != "close" and C >= H:
                        continue
                    T = L.price_trades(ss, dict(set=st, K=99, C=C, H=H, X="P"), "N")
                    dg.append({"set": st, "kind": kind, "H": str(H), "C": C, **B.diag(T), "mid_all": float(T.mid_move.mean())})
    res["diag_by_hold"] = dg
    ic = pd.read_csv(HERE / f"out/ic_bars_{split}.csv")
    res["bar_ic"] = {str(h): {"ic": float(g.groupby("day").ic.mean().mean()),
                              "t": float(g.groupby("day").ic.mean().mean() / g.groupby("day").ic.mean().std() * math.sqrt(g.day.nunique()))}
                     for h, g in ic.groupby("h")}
    json.dump(res, open(HERE / f"out/results_{split}.json", "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    pd.concat(trades).round(4).to_csv(HERE / f"out/trades_{split}.csv.gz", index=False)


if __name__ == "__main__":
    log = open(HERE / "out/score_log.txt", "a")
    if any(s in ("CHECK", "T2") for s in sys.argv[1:]):
        hc = check_hashes(); print(hc); log.write(f"hash check: {hc}\n")
        assert all(x.endswith("OK") for x in hc), "pre-registration hash mismatch"
    for sp in sys.argv[1:]:
        score(sp); log.write(f"scored {sp}\n")
