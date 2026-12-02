"""Score the frozen configs (configs.json) on one split, once.
Per config: n, mean % of premium after costs with day-clustered t, median, win rate, green days, green weeks,
best-day share and mean without the best day, calls and puts separately, gap vs the name-day-matched random-entry
control (primary) and vs the all-name random control, with cluster-robust t; costs x1.5 stress (headline) plus
sensitivities (measured spreads x1.0; x2.25); trades with a model-priced exit (fallback) reported separately.
    python score.py SPLIT -> out/results_SPLIT.json
Educational only - not financial advice."""
import json
import sys
import numpy as np
import pandas as pd
import idlib as L
import stats as ST
import opts

CFG = json.load(open(L.HERE / "configs.json"))


def pick(T, c, src=None):
    x = T[(T.src == (src or c["src"])) & (T.win == c["win"]) & (T["style"] == c["style"]) & (T.dte_b == c["dte_b"])
          & (np.isclose(T.dl, c["dl"]))]
    if c.get("names"):
        x = x[x.name.isin(c["names"])]
    return x


def one(T, c):
    r = c["rule"]
    S, R = pick(T, c), pick(T, c, "RAND")
    Rm = R[(R.name + R.date).isin(set(S.name + S.date))]
    out = ST.summ(S, r)
    out.update(ST.vs_random(S, Rm, r))
    out.update({k + "_all": v for k, v in ST.vs_random(S, R, r).items()})
    for side, nm in ((1, "calls"), (-1, "puts")):
        s = ST.summ(S[S.side == side], r)
        out[nm] = {k: s.get(k) for k in ("n", "mean", "t", "win")}
        g = ST.vs_random(S[S.side == side], Rm[Rm.side == side], r)
        out[nm].update(gap=g["gap"], gap_t=g["gap_t"])
    a = S.copy(); a["fb_" + r] = 0
    s = ST.summ(a, r); out["incl_fallback"] = {k: s.get(k) for k in ("n", "mean", "t")}
    out["names"] = S[S["fb_" + r] == 0].groupby("name")[r].agg(["size", "mean"]).round(4).reset_index().to_dict("records")
    return out


def main(sp):
    T0 = pd.read_parquet(L.DATA / f"trades_{sp}.parquet")
    T0 = T0[T0.src != "MAP"]
    res = {"split": sp, "configs": {}}
    for tag, stress, om in (("headline", 1.5, 1.5), ("measured_x1.0", 1.0, 1.0), ("stress_x2.25", 2.25, 1.5)):
        T = ST.add_returns(T0.copy(), opts.RULES, stress, om)
        for c in CFG:
            o = one(T, c)
            res["configs"].setdefault(c["id"], {})[tag] = o if tag == "headline" else \
                {k: o.get(k) for k in ("n", "mean", "t", "gap", "gap_t")}
    json.dump(res, open(L.HERE / "out" / f"results_{sp}.json", "w"), indent=1, default=float)
    rows = []
    for c in CFG:
        h = res["configs"][c["id"]]["headline"]
        rows.append((c["id"], h["n"], h["mean"], h["t"], h["green_days"], h["green_weeks"], h["best_day_share"],
                     h["mean_wo_best"], h["rand_mean"], h["gap"], h["gap_t"], h["gap_t_all"], h["calls"]["mean"],
                     h["puts"]["mean"], h["fb_share"]))
    print(pd.DataFrame(rows, columns=["id", "n", "mean", "t", "green_d", "green_w", "best_day", "mean_wo_best", "rand_m",
                                      "gap", "gap_t", "gap_t_all", "calls", "puts", "fb"]).round(3).to_string())


if __name__ == "__main__":
    main(sys.argv[1])
