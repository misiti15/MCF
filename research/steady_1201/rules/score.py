"""STEADY-1201 rules step 4: score the 20 frozen finalists ONCE on CHECK and T2 against the pre-registered pass bar.
Writes out/oos_results.json, out/oos_out.txt. Educational only - not financial advice."""
import json
import math
import os
import sys
import numpy as np
import pandas as pd
from scipy.stats import norm
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
from common import WORK  # noqa: E402
import library as L  # noqa: E402
import engine as E  # noqa: E402

OUT = H + "/out"
LOG = []
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.append(s)

FIN = json.load(open(OUT + "/finalists.json"))
DAYS = pd.read_parquet(f"{WORK}/days.parquet").set_index("date")
NF = len(FIN)
ZCRIT_RAW = float(norm.isf(norm.sf(2.5) / NF))
say(f"finalists {NF}; Bonferroni-{NF} corrected z >= 2.5 needs raw day-t >= {ZCRIT_RAW:.2f}")
rng = np.random.default_rng(1201)
RES = {}
for P in ["CHECK", "T2"]:
    Z = np.load(f"{WORK}/rows_{P}.npz", allow_pickle=True)
    dates_all = Z["dates"]
    days = np.unique(Z["date"]); ND = len(days)
    assert not any("2024-11-01" <= str(dates_all[d]) <= "2025-02-28" for d in days)
    dmap = np.full(len(dates_all), -1, np.int64); dmap[days] = np.arange(ND)
    dstr = np.array([str(dates_all[d]) for d in days])
    say(f"\n===== {P}: {len(Z['date'])} rows, {ND} sessions {dstr[0]}..{dstr[-1]}, {len(np.unique(Z['sym']))} symbols")
    spyt = np.array([DAYS.type.get(d, "na") for d in dstr])
    wk = pd.to_datetime(pd.Series(dstr)).dt.strftime("%G-%V").to_numpy(); mo = np.array([d[:7] for d in dstr])
    SIDE = {1: (Z["lol"], Z["hil"], Z["RL"], Z["GL"], Z["XL"], np.ones(len(Z["RL"]), bool)),
            -1: (Z["los"], Z["his"], Z["RS"], Z["GS"], Z["XS"], Z["shortable"])}
    # random-control pools keyed by (date, k)
    keyall = Z["date"].astype(np.int64) * 100 + Z["k"]
    pools = {}
    for s in (1, -1):
        R = SIDE[s][2]; ok = SIDE[s][5] & np.isfinite(R)
        kk = keyall[ok]; o = np.argsort(kk, kind="stable"); pools[s] = (kk[o], R[ok][o])
    RES[P] = []
    for f in FIN:
        s = f["side"]; combo = tuple(tuple(x) for x in f["combo"])
        lo, hi, R, G, XB, allowed = SIDE[s]
        mlo, mhi = L.combo_mask([L.BIT_OF[c] for c in combo])
        S, N, idx = E.run(lo, hi, mlo, mhi, R, XB, Z["date"], Z["sym"], Z["k"], allowed, dmap, ND, True)
        st = E.stats(S, N)
        n = st["n"]
        out = {"rank": f["rank"], "side": s, "desc": f["desc"], **{k: st[k] for k in ("n", "avg", "t", "tpd", "green")}}
        if n >= 3:
            r = R[idx]
            out["gross"] = float(np.nanmean(G[idx])); out["win"] = float((r > 0).mean())
            p1 = norm.sf(st["t"]) if np.isfinite(st["t"]) else 1.0
            out["z_bonf"] = float(norm.isf(min(1.0, p1 * NF))) if p1 * NF < 1 else -np.inf
            W = pd.Series(S).groupby(wk).sum(); M = pd.Series(S).groupby(mo).sum()
            out["green_weeks"] = float((W > 0).mean()); out["pos_months"] = float((M > 0).mean())
            out["by_spy"] = {t: float(S[spyt == t].sum()) for t in ("up", "down", "flat")}
            tot = float(S.sum()); out["total"] = tot
            ib = int(np.argmax(S)); out["best_share"] = float(S[ib] / tot) if tot > 0 else None
            out["avg_wo_best"] = float((tot - S[ib]) / max(1, n - N[ib]))
            out["worst_day"] = float(S.min())
            # random control
            kk, Rp = pools[s]; tk = keyall[idx]
            a = np.searchsorted(kk, tk, "left"); b = np.searchsorted(kk, tk, "right"); ln = b - a
            reps = np.array([Rp[a + np.floor(rng.random(len(a)) * ln).astype(int)].mean() for _ in range(200)])
            out["rand_mean"] = float(reps.mean()); out["rand_p95"] = float(np.percentile(reps, 95))
            out["rand_pct"] = float((reps < st["avg"]).mean())
            out["pass"] = {
                "R_t": bool(st["avg"] > 0 and out["z_bonf"] >= 2.5),
                "green_days": bool(st["green"] >= 0.60), "green_weeks": bool(out["green_weeks"] >= 0.70),
                "months": bool(out["pos_months"] >= 0.75),
                "spy_types": bool(all(v > 0 for v in out["by_spy"].values())),
                "one_day": bool(out["best_share"] is not None and out["best_share"] < 0.20),
                "random": bool(st["avg"] > out["rand_p95"])}
            out["all_pass"] = all(out["pass"].values())
        else:
            out["all_pass"] = False
        RES[P].append(out)
        if n >= 3:
            say(f"F{f['rank']:02d} {'L' if s > 0 else 'S'} n {n} tpd {st['tpd']:.1f} avg {st['avg']:+.4f} gross {out['gross']:+.4f} "
                f"t {st['t']:.2f} zB {out['z_bonf']:.2f} gd {st['green']:.2f} gw {out['green_weeks']:.2f} "
                f"mo {out['pos_months']:.2f} spy u/d/f {out['by_spy']['up']:+.0f}/{out['by_spy']['down']:+.0f}/"
                f"{out['by_spy']['flat']:+.0f} best {out['best_share'] if out['best_share'] is None else round(out['best_share'], 2)} "
                f"rand {out['rand_mean']:+.4f} p95 {out['rand_p95']:+.4f} passes {sum(out['pass'].values())}/7 "
                f"{'PASS' if out['all_pass'] else 'fail'}")
        else:
            say(f"F{f['rank']:02d} n {n} (too few)")
both = [f["rank"] for i, f in enumerate(FIN) if RES["CHECK"][i]["all_pass"] and RES["T2"][i]["all_pass"]]
say("\nfinalists passing on BOTH blocks:", both if both else "none")
json.dump(RES, open(OUT + "/oos_results.json", "w"), indent=1, default=float)
open(OUT + "/oos_out.txt", "w").write("\n".join(LOG) + "\n")
