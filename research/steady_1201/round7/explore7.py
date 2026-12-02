"""ROUND 7 FIT exploration of book variants on the walk-forward OOF scores of fit7.py (FIT test months 2025-05..09
only): entry mode (passive P / market M), K per day, decision times, stop width. Every cell is logged as a
configuration in out/configs_fit.jsonl (appended). Educational only - not financial advice."""
import json
import sys

import numpy as np

import common7 as K

OUT = K.HERE / "out"


def main():
    df = K.load("FIT")
    names = json.load(open(K.DATA / "oof_names.json"))
    O = {n: np.load(K.DATA / "oof" / (n.replace("/", "_") + ".npy")) for n in names}
    te = np.flatnonzero(np.isfinite(O[names[0]]))
    sub = df.iloc[te]
    days = sub.date.unique()
    pick = sys.argv[1:] or ["HGB_all_ctx", "HGB_fs40_ctx", "HGB_fs100_ctx", "RIDGE_fs40", "GRP_LIB", "GRP_MCF", "SUB_turns", "SPARSE3_tree", "SPARSE3_logit", "SPARSE10_tree"]
    LOG = open(OUT / "configs_fit.jsonl", "a")
    n = 0
    rows = []
    for nm in pick:
        s = O[nm][te]
        for mode in ("P", "M"):
            for stop in ("10", "05"):
                for Kk, times in ((10, None), (20, None), (10, [1]), (6, [0, 2, 4])):
                    T = K.books(sub, s, Kk, mode, stop, 0.05, times)
                    st = K.C4.dstats(T, days)
                    r = dict(stage="explore", model=nm, mode=mode, stop=stop, K=Kk, times=str(times),
                             **{k: st.get(k) for k in ("n", "r", "t", "gross", "cost", "green_days", "green_weeks", "pos_months", "tpd", "r_L", "r_S")})
                    LOG.write(json.dumps(r, default=float) + "\n"); n += 1
                    rows.append(r)
                    print(f"{nm:16s} {mode} s{stop} K{Kk:2d} {str(times):9s} n={st.get('n'):5d} R={st.get('r', np.nan):+.4f} t={st.get('t', np.nan):+.2f} "
                          f"gross={st.get('gross', np.nan):+.4f} cost={st.get('cost', np.nan):.4f} gd={st.get('green_days', 0):.2f}", flush=True)
    c = json.load(open(OUT / "fit_counts.json")); c["configs"] += n; c["explore_configs"] = c.get("explore_configs", 0) + n
    json.dump(c, open(OUT / "fit_counts.json", "w"))
    print("logged", n)


if __name__ == "__main__":
    main()
