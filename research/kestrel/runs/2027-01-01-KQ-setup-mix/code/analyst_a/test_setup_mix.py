"""Tool checks T1, T2, T6 on synthetic lots (no real R read). Educational only - not financial advice.
Run: python3 test_setup_mix.py   (exit code 1 on any failure)"""
import json
import sys

import numpy as np

from setup_mix import fe_regression, setup_mix


def synth(seed, inside_gap, same_mix, n_groups=40, n_sess=30, n=60000):
    rng = np.random.default_rng(seed)
    g = rng.integers(0, n_groups, n)
    base = rng.normal(0, 0.15, n_groups)                    # groups differ anyway
    pa = np.full(n_groups, 0.5) if same_mix else np.clip(0.5 + 2.0 * base, 0.05, 0.95)   # better groups fill bucket A
    f = (rng.random(n) < pa[g]).astype(int)
    sess = rng.integers(0, n_sess, n)
    r = base[g] + inside_gap * f + rng.normal(0, 0.02, n) + rng.normal(0, 0.005, n_sess)[sess]
    if same_mix:                                            # identical mix exactly: balance each group
        for k in range(n_groups):
            i = np.flatnonzero(g == k); h = len(i) // 2
            r[i] -= inside_gap * f[i]; f[i] = 0; f[i[:h]] = 1; f[i[2 * h:]] = -1; r[i] += inside_gap * (f[i] == 1)
        keep = f >= 0
        g, f, sess, r = g[keep], f[keep], sess[keep], r[keep]
    return f, r, g, sess


def main():
    res, ok = {}, True
    # T1: zero gap inside every group, different mix
    f, r, g, s = synth(11, 0.0, False)
    o = setup_mix(f, r, g, s)
    t1 = abs(o["I"]["value"]) < 0.005 and abs(o["F"]["value"]) < 0.005 and abs(o["W"]["value"] - o["G"]["value"]) < 0.005
    res["T1"] = {"G": o["G"]["value"], "I": o["I"]["value"], "F": o["F"]["value"], "W": o["W"]["value"], "pass": bool(t1)}
    # T2: true inside gap +0.10R, identical mix
    f, r, g, s = synth(12, 0.10, True)
    o = setup_mix(f, r, g, s)
    t2 = abs(o["I"]["value"] - 0.10) < 0.01 and abs(o["F"]["value"] - 0.10) < 0.01 and abs(o["W"]["value"]) < 0.005
    res["T2"] = {"G": o["G"]["value"], "I": o["I"]["value"], "F": o["F"]["value"], "W": o["W"]["value"], "pass": bool(t2)}
    # T3 on synthetic (identity) and independence from the zero of R
    f, r, g, s = synth(13, 0.03, False, n_groups=25, n=8000)
    g = np.where(g > 20, np.where(f == 1, 100 + g, 200 + g), g)      # A-only and B-only groups
    o = setup_mix(f, r, g, s); o2 = setup_mix(f, r + 7.0, g, s)
    ident = abs(o["I"]["value"] + o["M"]["value"] + o["N"]["value"] - o["G"]["value"])
    zero = max(abs(o[k]["value"] - o2[k]["value"]) for k in ("G", "I", "M", "N", "W", "F", "D"))
    res["T3_synthetic"] = {"identity_error": ident, "shift_of_zero_max_change": zero, "pass": bool(ident < 1e-9 and zero < 1e-9)}
    # T6: weight formula = dummy-variable regression
    d6 = abs(o["F"]["value"] - fe_regression(f, r, g))
    res["T6_synthetic"] = {"difference": d6, "pass": bool(d6 < 1e-8)}
    # pooled level: one group -> I = F = G, W = 0
    o1 = setup_mix(f, r, None, s)
    res["pooled_level"] = {"pass": bool(abs(o1["I"]["value"] - o1["G"]["value"]) < 1e-12 and abs(o1["W"]["value"]) < 1e-12)}
    # jackknife se against the textbook iid se of a difference of means (iid lots, 50 sessions; mean ratio over 40 seeds)
    ratios = []
    for sd in range(40):
        rng = np.random.default_rng(sd); n = 4000
        f = rng.integers(0, 2, n); s = rng.integers(0, 50, n); r = rng.normal(0, 1, n)
        o = setup_mix(f, r, None, s)
        ratios.append(o["G"]["se"] / np.sqrt(r[f == 1].var(ddof=1) / (f == 1).sum() + r[f == 0].var(ddof=1) / (f == 0).sum()))
    res["jackknife_se"] = {"mean_ratio_to_textbook_iid": float(np.mean(ratios)), "sd_of_ratio": float(np.std(ratios)),
                           "pass": bool(abs(np.mean(ratios) - 1) < 0.10)}
    for k, v in res.items():
        ok &= v["pass"]
    print(json.dumps(res, indent=1))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
