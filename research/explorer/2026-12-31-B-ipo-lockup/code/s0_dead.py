"""B23 step 0: dead tickers (adapted from B19 s0_dead.py). Alpaca's asset list leaves out many delisted names (TWTR, APRN, SWCH, ZY ...)
whose bars still exist, so every possible 1-4 letter ticker that is NOT on the asset list is tested with monthly raw SIP bars
(1,000 tickers per request, two windows around the locked block). Unlike B19 there is no volume floor here: every ticker with any bar
is kept, with its first / last month per run (lib.segments), because a small dead IPO is still an IPO. Dead 5-letter tickers are not
searched (11.9M combinations). Tickers that were RENAMED return nothing under the old symbol (Alpaca maps them to the new one), so
they do not show up here twice.

Run AFTER 16:05 ET only:   B23_DATA=<scratch> python s0_dead.py            (about 920 requests + paging, 16 streams)
Request estimate only:     B23_DATA=<scratch> python s0_dead.py est
Checkpointed: one part file per 1,000-ticker chunk in <data>/parts/dead/; a restart skips the finished chunks.
Zero-volume placeholder months are dropped in lib.month_rows, so a dead ticker ends in its real last month.
Educational only - not financial advice."""
import itertools, string, sys
import pandas as pd, lib

D = lib.D; CH = 1000


def tickers():
    a = set(pd.read_parquet(D + "/assets.parquet").symbol)
    return [t for t in ("".join(p) for n in (1, 2, 3, 4) for p in itertools.product(string.ascii_uppercase, repeat=n)) if t not in a]


if __name__ == "__main__":
    T = tickers(); B = [T[i:i + CH] for i in range(0, len(T), CH)]
    print(len(T), "tickers not on the asset list ->", len(B), "chunks x", len(lib.W), "windows =", len(B) * len(lib.W), "requests + paging (est. +60)", flush=True)
    if sys.argv[1:] == ["est"]: raise SystemExit
    lib.assert_closed()
    d = lib.run_parts("dead", [((b[0], b[-1], len(b)), b) for b in B], lib.scan_months, lib.SEG_COLS).sort_values(["sym", "seg"]); d.to_parquet(D + "/dead_segs.parquet")
    print(d.sym.nunique(), "dead tickers with bars;", len(d), "runs; requests logged so far", lib.nreq())
    print("first month by year:", d[d.seg == 0].m0.str[:4].value_counts().sort_index().to_dict())
    L = d.sort_values("seg").groupby("sym").m1.last(); print("known dead names found / last month:", {s: L.get(s, "MISSING") for s in ("TWTR", "SIVB", "ATVI", "APRN", "SWCH", "ZY", "AAIC", "BBBY")})
    print("expected last months: TWTR 2022-10, SIVB 2023-03, ATVI 2023-10, APRN 2023-11, SWCH 2022-12, ZY 2022-10 (a later month = placeholder bars got through: STOP)")
