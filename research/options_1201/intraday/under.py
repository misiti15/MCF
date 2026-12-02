"""Underlying data for one split: SIP 1-minute bars 09:30-16:00 (split-adjusted) for the 11 option names + 3 sector
SPDRs, daily bars (split-adjusted and raw: raw/split factor maps prices to listed strikes), sessions (full days only).
    python under.py SPLIT      -> OIDATA/ubars_SPLIT.parquet, udaily_SPLIT.parquet
Resumable (one part per chunk).  Educational only - not financial advice."""
import sys
import pandas as pd
import idlib as L

HALF = {"2024-07-03", "2024-11-29", "2024-12-24", "2025-07-03", "2025-11-28", "2025-12-24", "2026-11-27"}   # 13:00 closes


def chunks(a, b, days=7):
    s = pd.Timestamp(a)
    while s <= pd.Timestamp(b):
        e = min(s + pd.Timedelta(days=days - 1), pd.Timestamp(b))
        yield str(s.date()), str(e.date())
        s = e + pd.Timedelta(days=1)


def main(sp):
    part = L.DATA / f"ub_{sp}"; part.mkdir(exist_ok=True)
    # daily
    fd = L.DATA / f"udaily_{sp}.parquet"
    if not fd.exists():
        ds = []
        for a, b in L.DSEG[sp]:
            A = L.stock_bars(L.USYMS, a, b, "1Day", "split")
            R = L.stock_bars(L.USYMS, a, b, "1Day", "raw")[["sym", "t", "c"]].rename(columns={"c": "c_raw"})
            ds.append(A.merge(R, on=["sym", "t"], how="left"))
        D = pd.concat(ds)
        D["date"] = D.t.dt.strftime("%Y-%m-%d"); D["fac"] = D.c_raw / D.c
        D.drop(columns="t").to_parquet(fd)
    D = pd.read_parquet(fd)
    days = sorted(d for d in D[D.sym == "SPY"].date if L.in_split(d, sp))
    todo = []
    for a, b in L.SPLITS[sp]:
        for x, y in chunks(a, b):
            if not (part / f"{x}.parquet").exists():
                todo.append((x, y))

    def one(xy):
        x, y = xy
        B = L.stock_bars(L.USYMS, x, y, "1Min", "split")
        if len(B):
            B["date"] = B.t.dt.strftime("%Y-%m-%d")
            B["m"] = ((B.t - B.t.dt.normalize()).dt.total_seconds() // 60 - 570).astype(int)
            B = B[(B.m >= 0) & (B.m < 390)].drop(columns="t")
        B.to_parquet(part / f"{x}.parquet")
        return len(B)
    print(sp, "chunks to fetch", len(todo), flush=True)
    L.pmap(one, todo, 8)
    U = pd.concat([pd.read_parquet(f) for f in sorted(part.glob("*.parquet"))])
    U = U[U.date.isin(days)]
    # full sessions only: SPY must print in the last 5 minutes (drops 13:00 early closes)
    vol = U[(U.sym == "SPY") & (U.m >= 240)].groupby("date").v.sum()
    full = set(vol[vol > 0].index) - HALF
    U = U[U.date.isin(full)]
    U.to_parquet(L.DATA / f"ubars_{sp}.parquet")
    print(sp, "sessions", U.date.nunique(), "rows", len(U), "dropped short", sorted(set(days) - full), L.STATS)


if __name__ == "__main__":
    main(sys.argv[1])
