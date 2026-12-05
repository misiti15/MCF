"""PREREG_ADD2 DIAG-A (gross map, all configs, all windows; raw signals and book) and DIAG-B (by data source).
Information only: nothing is selected from it. Educational only - not financial advice."""
import json
import numpy as np, pandas as pd
import sclib as L
import scengine as E

RES = L.SCD / "res"


def dt(r, d):
    s = pd.Series(r).groupby(np.asarray(d)).sum()
    return round(float(s.mean() / (s.std(ddof=1) / np.sqrt(len(s)))), 2) if len(s) > 2 else None


def main():
    W = {"T3": pd.concat([pd.read_parquet(RES / "T3_base.parquet"), pd.read_parquet(RES / "T3_add1.parquet")], ignore_index=True),
         "T2": pd.read_parquet(RES / "T2_diag.parquet"),
         "2024-26": pd.concat([pd.read_parquet(RES / "P24_diag.parquet"), pd.read_parquet(RES / "P25_diag.parquet")], ignore_index=True)}
    out = {}; rows = []
    for w, T in W.items():
        B = E.book(T)
        for cid in sorted(T.cfg.unique()):
            a = T[T.cfg == cid]; b = B[B.cfg == cid]
            o = dict(win=w, cfg=cid, raw_n=len(a), raw_gross=round(float(a.gross.mean()), 4), raw_gross_t=dt(a.gross, a.date),
                     raw_sc=round(float(a.sc.mean()), 4), book_n=len(b),
                     book_gross=round(float(b.gross.mean()), 4) if len(b) else None,
                     book_sc=round(float(b.sc.mean()), 4) if len(b) else None,
                     book_sc_t=dt(b.sc, b.date) if len(b) > 3 else None)
            for s, g in a.groupby("src"):
                o[f"raw_gross_{s}"] = round(float(g.gross.mean()), 4); o[f"n_{s}"] = len(g)
            rows.append(o)
        a = T
        out[w] = dict(raw_n=len(a), raw_gross_all=round(float(a.gross.mean()), 4),
                      median_cfg_raw_gross=round(float(a.groupby("cfg").gross.mean().median()), 4),
                      median_cfg_book_gross=round(float(B.groupby("cfg").gross.mean().median()), 4),
                      by_src={s: [len(g), round(float(g.gross.mean()), 4)] for s, g in a.groupby("src")})
    df = pd.DataFrame(rows)
    df.to_csv("out/diag_map.csv", index=False)
    json.dump(out, open("out/diag_summary.json", "w"), indent=1)
    print(json.dumps(out, indent=1))
    print(df[["win", "cfg", "raw_n", "raw_gross", "raw_gross_t", "raw_sc", "book_n", "book_gross", "book_sc", "book_sc_t"]].to_string())


if __name__ == "__main__":
    main()
