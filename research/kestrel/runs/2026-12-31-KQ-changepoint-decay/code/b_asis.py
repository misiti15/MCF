"""KQ-07 analyst B: re-threshold the BOCPD family primary (B-BOC-l60-L10, X1) to a given false-alarm rate and score
RMD20 on the -0.40R step (tau 26, EVAL worlds). For the integration stage: PREREG section 4 asks for the outside
primaries at the natural false-alarm rate of analyst C's three as-is rule points; analyst B does not read C's files.
Educational only - not financial advice. Source: Live, LR8 after costs, redrawn DEV sessions (idx 0..39) only.

  PYTHONDONTWRITEBYTECODE=1 python3 code/b_asis.py 0.031 0.22 0.008 [--out results/b_asis_rethreshold.csv]
Rates below 1% or above 50% are returned as "not matchable" (PREREG 4).
"""
import sys

import numpy as np
import pandas as pd

import b_blockS as bs
from b_core import PRIMARY, ANCHOR


def main(fars, out):
    M = bs.run(dict(st="X1", lo=0, hi=2000))
    rows = []
    ok = [f for f in fars if 0.01 <= f <= 0.50]
    thr = {(c, f): float(np.quantile(M[c].ravel(), 1 - f, method="higher")) for c in (PRIMARY, ANCHOR) for f in ok}
    bs.ALPHAS = tuple(ok)
    conf = bs.run(dict(st="X1", lo=2000, hi=4000, thr=thr)) if ok else {}
    ev = bs.run(dict(st="X1", lo=6000, hi=8000, thr=thr, plant=("step", -0.40, 26))) if ok else {}
    for f in fars:
        for c in (PRIMARY, ANCHOR):
            if f not in ok:
                rows.append(dict(config=c, target_far=f, matchable=0)); continue
            d = bs.delay_tables(ev[(c, f)], 26)
            rows.append(dict(config=c, target_far=f, matchable=1, threshold=thr[(c, f)],
                             far_confirm=bs.far_from_first(conf[(c, f)])[0], rmd20_step040_eval=float(np.nanmean(d["rmd20"])),
                             pd10=float(np.nanmean(d["pd10"])), pd20=float(np.nanmean(d["pd20"]))))
    R = pd.DataFrame(rows)
    print(R.to_string())
    if out:
        R.to_csv(out, index=False, float_format="%.8g")


if __name__ == "__main__":
    a = sys.argv[1:]
    out = a[a.index("--out") + 1] if "--out" in a else None
    main([float(v) for v in a if v[0].isdigit()], out)
