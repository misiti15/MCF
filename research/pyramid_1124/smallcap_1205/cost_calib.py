"""SC cost calibration (PREREG section 4): prevailing SIP NBBO at 10:00 / 12:00 / 14:30 ET on a fixed random sample of
selected in-play name-days, 40 per (price x ADV) cell per window (T3, T2), seed 1205. Market-data GET only.
Output: out/spread_cells.json (mean relative spread, bps). Educational only - not financial advice."""
import json, numpy as np, pandas as pd, sclib as L
PB = [1, 2, 5, 10, 20, 50.0001]; PBL = ["1-2", "2-5", "5-10", "10-20", "20-50"]
AB = [2e6, 5e6, 20e6, 1e18]; ABL = ["2-5M", "5-20M", "20M+"]


def cell(price, adv):
    p = pd.cut(pd.Series(price), PB, labels=PBL, right=False).astype(str)
    a = pd.cut(pd.Series(adv), AB, labels=ABL, right=False).astype(str)
    return (p + "|" + a).to_numpy()


def quote_at(sym, t):
    ts = pd.Timestamp(t, tz=L.TZ).tz_convert("UTC")
    for back in (60, 900):
        j = L.get(f"https://data.alpaca.markets/v2/stocks/{sym}/quotes",
                  {"start": (ts - pd.Timedelta(seconds=back)).strftime("%Y-%m-%dT%H:%M:%SZ"), "end": ts.strftime("%Y-%m-%dT%H:%M:%SZ"),
                   "limit": 50, "feed": "sip", "sort": "desc"})
        for q in j.get("quotes") or []:
            b, a = q.get("bp", 0), q.get("ap", 0)
            if b > 0 and a > b and (a - b) / ((a + b) / 2) <= 0.20:
                return (a - b) / ((a + b) / 2) * 1e4
    return np.nan


if __name__ == "__main__":
    f = pd.read_parquet(L.SCD / "dfeat.parquet", columns=["date", "sym", "pc", "adv20", "uni", "sel", "win"])
    f = f[f.uni & f.sel & f.win.isin(["T3", "T2"])].copy()
    f["cell"] = cell(f.pc.to_numpy(), f.adv20.to_numpy())
    smp = f.groupby(["win", "cell"], group_keys=False).apply(lambda g: g.sample(min(40, len(g)), random_state=1205))
    jobs = [(r.date, r.sym, t, r.win, r.cell) for r in smp.itertuples() for t in ("10:00", "12:00", "14:30")]
    for d, *_ in jobs: L.assert_open(d)
    res = L.pmap(lambda j: quote_at(j[1], f"{j[0]} {j[2]}"), jobs, 16)
    q = pd.DataFrame(jobs, columns=["date", "sym", "t", "win", "cell"]); q["bps"] = res
    q.to_parquet(L.SCD / "quote_sample.parquet", index=False)
    out = {}
    for c, g in q.groupby("cell"):
        out[c] = {"mean_bps": round(float(g.bps.mean()), 1), "median_bps": round(float(g.bps.median()), 1),
                  "p75_bps": round(float(g.bps.quantile(.75)), 1), "n": int(g.bps.notna().sum()), "missing": int(g.bps.isna().sum()),
                  "T3_mean": round(float(g[g.win == "T3"].bps.mean()), 1), "T2_mean": round(float(g[g.win == "T2"].bps.mean()), 1)}
    json.dump(out, open("out/spread_cells.json", "w"), indent=1)
    print(pd.DataFrame(out).T.to_string()); print(L.STATS)
