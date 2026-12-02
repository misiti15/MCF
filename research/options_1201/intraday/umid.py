"""Part A: underlying NBBO midpoints at the Part-A decision times (09:45, 10:00, 10:30, 11:00, 11:30, 12:00) and at
15:30 ET for every name-day of a split (prevailing quote at the minute mark, raw prices).
    python umid.py SPLIT -> OIDATA/umid_SPLIT.parquet  (resumable parts)
Educational only - not financial advice."""
import sys
import numpy as np
import pandas as pd
import idlib as L

MARKS = {15: "09:45", 30: "10:00", 60: "10:30", 90: "11:00", 120: "11:30", 150: "12:00", 360: "15:30"}


def main(sp):
    part = L.DATA / f"umid_{sp}"; part.mkdir(exist_ok=True)
    days = sorted(pd.read_parquet(L.DATA / f"ubars_{sp}.parquet", columns=["date"]).date.unique())
    todo = [d for d in days if not (part / f"{d}.parquet").exists()]

    def one(d):
        rows = []
        for n in L.NAMES:
            for g, hm in MARKS.items():
                b, a = L.quote_at(n, L.et(d, hm))
                rows.append((n, d, g, b, a))
        pd.DataFrame(rows, columns=["name", "date", "g", "bid", "ask"]).to_parquet(part / f"{d}.parquet")
    L.pmap(one, todo, 12)
    Q = pd.concat([pd.read_parquet(f) for f in part.glob("*.parquet")])
    Q["mid"] = (Q.bid + Q.ask) / 2
    Q.to_parquet(L.DATA / f"umid_{sp}.parquet")
    print(sp, len(Q), "missing", int(Q.mid.isna().sum()), L.STATS)


if __name__ == "__main__":
    main(sys.argv[1])
