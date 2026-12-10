"""Batch wrapper around the EXISTING pack harness logic (score_rule.py: lab frames + mcf.research.gates.lab_trades,
LR8-basis costs, one trade per symbol-day, RANDOM baseline on the same symbol-days). Loads the open months once,
keeps only earnings event-day / day-after symbol-days (every config below is a subset of them), runs every config.
Educational only - not financial advice."""
import sys, json
from pathlib import Path
import numpy as np, pandas as pd, pyarrow.dataset as ds
sys.path.insert(0, "/home/user/MCF/research/history2y"); sys.path.insert(0, "/home/user/MCF")
import lib  # noqa
from mcf.research.gates import lab_trades  # noqa
PACK = Path(sys.argv[1]); OUT = Path(sys.argv[2]); CFG = json.load(open(sys.argv[3]))
LK = ("2024-11-01", "2025-02-28")
DAYF = ["earn_event", "earn_win4", "letf_or_inverse", "shortable_etb", "liquid", "tradable", "ret_1d", "or_range_atr", "or_pos"]
P = pd.read_csv(PACK / "precursors.csv.gz", usecols=["symbol", "date"] + DAYF, low_memory=False).rename(columns={"shortable_etb": "short_ok"})
assert not P.date.between(*LK).any()
dates = sorted(P.date.unique()); di = {d: i for i, d in enumerate(dates)}
P["si"] = P.date.map(di)
prev = P[P.earn_event == True][["symbol", "si"]].copy(); prev["si"] += 1; prev["prev_earn_event"] = True
P = P.merge(prev, on=["symbol", "si"], how="left"); P["prev_earn_event"] = P.prev_earn_event.fillna(False).astype(bool)
# never chain across the locked block: predecessor must be within 5 calendar days
gapd = pd.Series(pd.to_datetime(dates)).diff().dt.days.fillna(99).to_numpy()
P.loc[gapd[P.si.to_numpy()] > 5, "prev_earn_event"] = False
P = P[(P.earn_event == True) | P.prev_earn_event].drop(columns="si")
print("candidate symbol-days", len(P), file=sys.stderr)
F = []
for m in lib.months():
    assert m not in lib.LOCKED_MONTHS
    f = ds.dataset(str(lib.DATA / "frames" / f"month={m}"), format="parquet").to_table().to_pandas()
    f["symbol"] = f.symbol.astype(str); f["date"] = pd.to_datetime(f.date).dt.strftime("%Y-%m-%d")
    assert not f.date.between(*LK).any()
    f = f.merge(P, on=["symbol", "date"], how="inner")
    F.append(f); print(m, len(f), file=sys.stderr, flush=True)
f = pd.concat(F, ignore_index=True)
for b in ["earn_event", "earn_win4", "letf_or_inverse", "short_ok", "liquid", "tradable", "prev_earn_event"]:
    f[b] = f[b].fillna(False).astype(bool)
f = f.sort_values(["symbol", "date", "tod"], kind="mergesort").reset_index(drop=True)
sp = lambda d: "FIT" if d < "2025-09-01" else ("VALIDATE" if d <= "2026-10-31" else "LIVE_OOS")


def stats(x, nsess):
    if not len(x):
        return dict(n=0)
    d = x.groupby("date").r.agg(["sum", "mean", "size"]); tot = x.r.sum(); best = d["sum"].idxmax(); top2 = d["sum"].nlargest(2).index
    wo = x[x.date != best].r.mean() if len(d) > 1 else np.nan
    wo2 = x[~x.date.isin(top2)].r.mean() if len(d) > 2 else np.nan
    t = d["mean"].mean() / (d["mean"].std(ddof=1) / np.sqrt(len(d))) if len(d) > 2 else np.nan
    return dict(n=int(len(x)), sessions=int(len(d)), avg_r=round(x.r.mean(), 4), wo_best=round(wo, 4),
                best_share=round(d["sum"].max() / tot, 3) if tot > 0 else None, wo_top2=round(wo2, 4), day_t=round(t, 2),
                total_r=round(tot, 2), r_per_session=round(tot / nsess, 4))


NS = {"FIT": 149, "VALIDATE": 294, "LIVE_OOS": 23}
res, alltr = [], []
for c in CFG:
    rng = np.random.default_rng(7)
    inw = f.tod.between(*c["window"]) & f.liquid & ~f.letf_or_inverse
    if c["side"] == "short":
        inw &= f.short_ok
    mask = inw & f.eval(c["expr"]).fillna(False).astype(bool)
    t = lab_trades(f, mask.to_numpy(), c["side"], c["geom"])
    t["date"] = t.date.astype(str); t["split"] = t.date.map(sp); t["cfg"] = c["id"]; t["side"] = c["side"]
    sd = set(zip(t.symbol, t.date))
    cand = f[inw & pd.Series(list(zip(f.symbol, f.date))).isin(sd).to_numpy()]
    R = pd.DataFrame(columns=t.columns)
    if len(cand):
        pick = cand.groupby(["symbol", "date"]).sample(1, random_state=int(rng.integers(1e9))).index
        rm = np.zeros(len(f), bool); rm[pick] = True
        R = lab_trades(f, rm, c["side"], c["geom"]); R["date"] = R.date.astype(str); R["split"] = R.date.map(sp)
    row = dict(c)
    for s in NS:
        row[s] = stats(t[t.split == s], NS[s]); row[s + "_RANDOM"] = stats(R[R.split == s], NS[s])
    comb = t[t.split != "LIVE_OOS"]; row["T1comb"] = stats(comb, 443)
    res.append(row); alltr.append(t)
    print(c["id"], row["FIT"].get("avg_r"), row["VALIDATE"].get("avg_r"), file=sys.stderr, flush=True)
json.dump(res, open(OUT / (Path(sys.argv[3]).stem + "_res.json"), "w"), indent=1, default=str)
pd.concat(alltr).to_csv(OUT / (Path(sys.argv[3]).stem + "_trades.csv.gz"), index=False)
