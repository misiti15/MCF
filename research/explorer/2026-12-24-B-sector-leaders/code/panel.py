"""Shared B4 panel: one row per date x ETF x decision minute, signal columns (known at c) and outcome columns kept apart.
Writes panel_sig.parquet (all dates), panel_out.parquet (FIT + VALID) and panel_out_TEST.parquet (opened once, by the scorer of the frozen
finalists). No statistic of any outcome is printed here. Educational only - not financial advice."""
import glob, os, sys
import numpy as np, pandas as pd
ROOT = os.environ["B4_DATA"]
CORE = "XLK XLF XLE XLI XLV XLY XLP XLU XLB XLRE XLC".split()
EXT = "SMH XBI KRE IGV GDX XOP ITB XRT IYT IBB OIH KBE".split()
IDX = "SPY QQQ IWM RSP".split()
CS = [600, 630, 660, 690, 720, 750, 780, 810, 840, 870]   # T1/T3 use 630, 690, 780; T2 uses all from 630
W = 60; TEST0 = "2025-04-01"
raw = pd.concat([pd.read_parquet(f) for f in glob.glob(f"{ROOT}/raw/*.parquet")], ignore_index=True)
assert not ((raw.date >= "2024-11-01") & (raw.date <= "2025-02-28")).any()
raw = raw.drop_duplicates(["sym", "date", "m"])
spyv = raw[raw.sym == "SPY"]; v = spyv.assign(l8=spyv.m >= 785).groupby(["date", "l8"]).v.sum().unstack(fill_value=0)
half = set(v.index[(v[True] / (v[True] + v[False])) < 0.25]); print("half days:", sorted(half))
raw = raw[~raw.date.isin(half)]
grid = list(range(570, 960, 5)); dates = np.array(sorted(raw[raw.sym == "SPY"].date.unique()))
O = {}; C = {}; V = {}
for s, g in raw.groupby("sym"):
    p = g.pivot(index="date", columns="m", values=["o", "c", "v"]).reindex(dates)
    O[s] = p["o"].reindex(columns=grid); C[s] = p["c"].reindex(columns=grid); V[s] = p["v"].reindex(columns=grid).fillna(0)
R0 = {s: np.log(C[s] / O[s]) for s in O}   # open-to-close return of each 5-minute bar, no filling
def split_factor(s):  # raw/all daily ratio jumps > 10% in one day = split; multiply past prices by it
    r = pd.read_parquet(f"{ROOT}/daily/{s}_raw.parquet").set_index("date").c / pd.read_parquet(f"{ROOT}/daily/{s}_all.parquet").set_index("date").c
    r = r.sort_index(); j = r / r.shift(1); return j[(j > 1.1) | (j < 0.9)]
def atr14(s, g):     # 14 prior sessions, regular-hours bars only, as a fraction of price; no previous close across splits / the locked gap / XLF spin-off
    d = g.groupby("date").agg(h=("h", "max"), l=("l", "min")); d["c"] = g.sort_values("m").groupby("date").c.last(); d = d.reindex(dates)
    skip = set(split_factor(s).index) | {"2025-03-03"} | ({"2016-09-19"} if s == "XLF" else set()); pc = d.c.shift(1); hl = d.h - d.l
    tr = np.maximum(hl, np.maximum((d.h - pc).abs(), (d.l - pc).abs())); tr[d.index.isin(skip)] = hl
    return (tr / d.c).rolling(14, min_periods=14).mean().shift(1)
rows = []; G = {s: g for s, g in raw.groupby("sym")}; COV = {}
def last_before(s, m):  # last close of a bar that ended at or before minute m
    return C[s].loc[:, :m - 5].ffill(axis=1).iloc[:, -1]
def px_at(s, m): return O[s][m].fillna(last_before(s, m))
for s in CORE + EXT + IDX:
    x = R0[s].to_numpy(); y = R0["SPY"].to_numpy(); ok = np.isfinite(x) & np.isfinite(y); X = np.where(ok, x, 0.); Y = np.where(ok, y, 0.)
    roll = lambda a: pd.Series(a, index=dates).rolling(W).sum().shift(1)
    cover = pd.Series(C[s].notna().mean(axis=1).to_numpy(), index=dates).rolling(W).mean().shift(1); n = roll(ok.sum(1).astype(float))
    b = ((roll((X * Y).sum(1)) - roll(X.sum(1)) * roll(Y.sum(1)) / n) / (roll((Y * Y).sum(1)) - roll(Y.sum(1)) ** 2 / n)).clip(0.2, 2.5)
    atr = atr14(s, G[s]); cumv = (V[s] * C[s].fillna(0)).cumsum(axis=1)
    def rms(i, m):   # root mean square of past i - b m over 60 sessions, with today's beta
        q = i.notna() & m.notna(); i, m = i.where(q), m.where(q); f = lambda a: a.rolling(W, min_periods=57).mean().shift(1)
        return np.sqrt(f(i * i) - 2 * b * f(i * m) + b * b * f(m * m))
    for c in CS:
        lead_i = np.log(C[s][c - 5] / O[s][590]); lead_m = np.log(C["SPY"][c - 5] / O["SPY"][590]); lead = lead_i - b * lead_m
        early = np.log(C[s][585] / O[s][570]) - b * np.log(C["SPY"][585] / O["SPY"][570])
        i30 = np.log(C[s][c - 5] / O[s][c - 30]); m30 = np.log(C["SPY"][c - 5] / O["SPY"][c - 30]); l30 = i30 - b * m30; en = c + 5
        d = pd.DataFrame({"date": dates, "sym": s, "c": c, "beta": b.values, "lead": lead.values, "spy_lead": lead_m.values, "early": early.values, "z": (lead / rms(lead_i, lead_m)).values,
            "z30": (l30 / rms(i30, m30)).values, "m30": m30.values, "atr": atr.values, "relvol": (cumv[c - 5] / cumv[c - 5].rolling(20).mean().shift(1)).values, "px": O[s][en].values, "px_spy": O["SPY"][en].values, "cover": cover.values})
        for nm, e, k in (("e", O, en), ("imm", O, c), ("late", C, en)):    # main entry; immediate; close of the entry bar
            for ex, xm in (("30", en + 30), ("60", en + 60), ("eod", 955)):
                d[f"f_{nm}_{ex}"] = (px_at(s, xm) / e[s][k] - 1).values; d[f"m_{nm}_{ex}"] = (px_at("SPY", xm) / e["SPY"][k] - 1).values
        d["spy_day"] = np.log(px_at("SPY", 955) / O["SPY"][590]).values
        rows.append(d)
P = pd.concat(rows, ignore_index=True); P["elig"] = P.z.notna() & (P.cover >= 0.95)
P["group"] = np.where(P.sym.isin(CORE), "CORE", np.where(P.sym.isin(EXT), "EXT", "IDX"))
P["split"] = np.select([P.date < "2016-04-01", P.date <= "2021-12-31", P.date <= "2024-10-31", P.date < TEST0], ["WARM", "FIT", "VALID", "WARM"], "TEST")
out = [k for k in P if k[:2] in ("f_", "m_")] + ["spy_day"]; key = ["date", "sym", "c", "split"]
P.drop(columns=out).to_parquet(f"{ROOT}/panel_sig.parquet")
P.loc[P.split.isin(["FIT", "VALID"]), key + out].to_parquet(f"{ROOT}/panel_out.parquet")
P.loc[P.split == "TEST", key + out].to_parquet(f"{ROOT}/panel_out_TEST.parquet")
g = P[(P.c == 690) & (P.group != "IDX")]; print(g.groupby("split").date.nunique()); print(g.assign(ok=g.elig).groupby(["sym", "split"]).ok.mean().unstack().round(2))
