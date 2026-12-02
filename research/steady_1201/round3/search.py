"""ROUND 3 FIT evaluation of named configs (FIT for A = 2024-10 + 2025-03..09; B-FIT = 2026-04-29..07-31, the only
news-covered pre-holdout window). Reads only the FIT tables. Usage: python search.py A01 A02 ... B01 ...
Educational only - not financial advice."""
import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ev3, sigs
from c3 import MD, assert_unlocked

rng = np.random.default_rng(3)


def load_fit(fam):
    T = pd.read_parquet(f"{MD}/{fam}_fit.parquet"); assert_unlocked(T.date)
    if fam == "A":
        assert set(T.split) == {"FIT"}
    else:
        assert set(T.split) == {"BFIT"}
    return ev3.add_costs(T)


def run(name, T, split_tag):
    fam = name[0]
    fn, times, H, k, note = (sigs.A if fam == "A" else sigs.B)[name]
    key = "fam" if fam == "A" else "sym"
    if fam == "B":
        T = T[T.W == times]
    D = T.drop_duplicates([key, "date", "t"]).set_index([key, "date", "t"])
    I = (sigs.ind_a if fam == "A" else sigs.ind_b)(D)
    sig = pd.Series(fn(I), index=D.index)
    tr = ev3.pick(T, sig, key, times if fam == "A" else sorted(D.index.get_level_values("t").unique()), H, k)
    s = ev3.stats(tr, folds=sigs.FOLDS_A if fam == "A" else sigs.FOLDS_B, ctrl_pool=T, key=key, rng=rng)
    return tr, s, note


if __name__ == "__main__":
    tabs = {}
    for name in sys.argv[1:]:
        f = name[0]
        if f not in tabs:
            tabs[f] = load_fit(f)
        tr, s, note = run(name, tabs[f], "FIT")
        n = ev3.log_fit(dict(name=name, note=note, split="FIT" if f == "A" else "BFIT", stats=s))
        print(f"[{n}] " + ev3.show(name, s), "|", note, "| ctrl p95", s.get("ctrl_p95"), "pct", s.get("ctrl_pct"))
